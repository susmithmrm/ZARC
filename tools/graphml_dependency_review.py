# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Review one exact optional test dependency introduction in a bounded release-prep fixture."""
import argparse
from email.parser import BytesParser
import hashlib
import json
import platform
from pathlib import Path
import re
import subprocess
import zipfile

BASELINE = "06ebd6b50bcf3c407b0ea281f8352158f4b60b64"
LOCK = "tests/trace_graphml-requirements.txt"
EXPECTED = re.compile(r"networkx==([0-9.]+) --hash=sha256:([a-f0-9]{64})")


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def lock_identity(raw):
    lines = [line.strip() for line in raw.decode().splitlines() if line.strip() and not line.startswith("#")]
    need(len(lines) == 1, "only the single selected dependency is covered")
    match = EXPECTED.fullmatch(lines[0])
    need(match is not None, "exact selected dependency version and wheel digest required")
    return match.groups()


def inspect_wheel(path, version, expected):
    need(path.is_file() and 0 < path.stat().st_size <= 8 * 1024 * 1024, "wheel size")
    raw = path.read_bytes()
    need(digest(raw) == expected, "actual wheel digest differs from reviewed lock")
    from io import BytesIO
    with zipfile.ZipFile(BytesIO(raw)) as archive:
        entries = [item for item in archive.infolist() if item.filename.endswith(".dist-info/METADATA")]
        need(len(entries) == 1 and entries[0].file_size <= 262144, "unique bounded wheel metadata")
        metadata_raw = archive.read(entries[0])
    notes = BytesParser().parsebytes(metadata_raw)
    need(notes.get_all("Name") == ["networkx"] and notes.get_all("Version") == [version],
         "wheel metadata identity differs")
    license_classifiers = sorted(c for c in notes.get_all("Classifier", []) if c.startswith("License :: "))
    requires_python = notes.get_all("Requires-Python", [])
    requires_dist = notes.get_all("Requires-Dist", [])
    need(len(requires_python) == 1 and license_classifiers, "published Python and license declarations required")
    need(all(re.search(r"\bextra\s*==", dep) is not None for dep in requires_dist),
         "default transitive dependencies exceed the selected review scope")
    return {"metadata_sha256": digest(metadata_raw), "requires_python": requires_python[0],
            "license_declarations": license_classifiers, "default_dependencies": [],
            "optional_dependency_declaration_count": len(requires_dist)}


def compatibility(report, revision, version):
    need(report.get("source_commit") == revision and report.get("implementation") == "NetworkX" and
         report.get("implementation_version") == version and report.get("statuses_preserved") is True and
         report.get("approval_inferred") is False and report.get("nodes") == 10 and report.get("links") == 9,
         "actual scoped GraphML compatibility report missing or stale")
    return "OBSERVED_SCOPED_ROUNDTRIP"


def git(*args):
    return subprocess.check_output(["git", *args], text=True, timeout=15).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wheel", type=Path)
    parser.add_argument("exchange_report", type=Path)
    args = parser.parse_args()
    revision = git("rev-parse", "HEAD")
    git("merge-base", "--is-ancestor", BASELINE, revision)
    need(not git("ls-tree", BASELINE, "--", LOCK), "dependency lock already present at selected predecessor")
    need(not git("status", "--porcelain", "--untracked-files=no"), "tracked checkout is not clean")
    raw = Path(LOCK).read_bytes()
    version, expected = lock_identity(raw)
    metadata = inspect_wheel(args.wheel, version, expected)
    replay_raw = args.exchange_report.read_bytes()
    observed = compatibility(json.loads(replay_raw), revision, version)
    print(json.dumps({"schema": 1, "source_commit": revision, "prior_scope_revision": BASELINE,
                      "dependency_change": "INTRODUCED_OPTIONAL_TEST_DEPENDENCY",
                      "dependency": {"name": "networkx", "version": version, "wheel_sha256": expected,
                                     "lock_sha256": digest(raw), **metadata},
                      "candidate_compatibility": observed, "compatibility_report_sha256": digest(replay_raw),
                      "observed_python": platform.python_version(), "support_lifecycle_verification": "OPEN", "legal_license_review": "OPEN",
                      "approved_inventory_and_upgrade_policy": "OPEN", "release_admission": "OPEN"},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
