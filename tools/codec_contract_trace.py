# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Run a fixture-level codec consistency sample and emit both trace directions."""
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
CANONICAL = ROOT / "docs" / "requirements-v2" / "Z12.csv"
SOURCES = ("include/zarc/control.h", "include/zarc/observation_codec.h",
           "src/observation_codec.c", "tests/codec_contract_trace.c", "tools/codec_contract_trace.py")
# The fixture contracts deliberately implement only bounded slices of these requirements.
CASES = {
    "OCF-01": ("encode/decode signed little-endian layout", ("ZARC-CON-031",)),
    "OCF-02": ("fixed width and unchanged outputs on wrong size", ("ZARC-CON-023", "ZARC-CON-031")),
    "OCF-03": ("eligible quality octets and unchanged outputs on refusal", ("ZARC-CON-031",)),
    "OCF-04": ("closed synthetic numeric envelope and unchanged outputs on refusal", ("ZARC-CON-031",)),
}
VERIFICATIONS = {"ZARC-CON-023": "T-CON-023", "ZARC-CON-031": "T-CON-031"}


def source_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def command(argv):
    return subprocess.run(argv, cwd=ROOT, check=True, stdout=subprocess.PIPE,
                          text=True, timeout=30).stdout


def run():
    with CANONICAL.open(newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["ID"] in VERIFICATIONS]
    if len(rows) != len(VERIFICATIONS) or {r["ID"]: r["Verification_ID"] for r in rows} != VERIFICATIONS:
        raise ValueError("canonical trace references changed")
    by_requirement = {
        row["ID"]: {
            "fixture_cases": [case for case, (_topic, ids) in CASES.items() if row["ID"] in ids],
            "verification_id": row["Verification_ID"],
            "requirement_and_acceptance_sha256": hashlib.sha256(
                json.dumps([row["Requirement"], row["Acceptance"]], separators=(",", ":")).encode()
            ).hexdigest(),
        }
        for row in rows
    }
    compiler = os.environ.get("CC", "cc")
    with tempfile.TemporaryDirectory() as work:
        binary = Path(work) / "codec-trace"
        command([compiler, "-std=c17", "-Wall", "-Wextra", "-Wpedantic", "-Werror", "-Iinclude",
                 "src/observation_codec.c", "tests/codec_contract_trace.c", "-o", str(binary)])
        if command([str(binary), "--list"]).splitlines() != list(CASES):
            raise ValueError("compiled tests and trace cases differ")
        by_case = {}
        for case, (decision, requirements) in CASES.items():
            if command([str(binary), case]).splitlines() != [case]:
                raise ValueError(f"{case}: case report mismatch")
            by_case[case] = {"fixture_design": decision, "requirements": list(requirements), "executed": True}
        result = {
            "checkout": command(["git", "rev-parse", "HEAD"]).strip(),
            "compiler": command([compiler, "--version"]).splitlines()[0],
            "source_sha256": {path: source_hash(ROOT / path) for path in SOURCES},
            "executable_sha256": source_hash(binary),
            "requirement_to_fixture": by_requirement,
            "fixture_to_requirement": by_case,
            "scope": "host-synthetic-codec-only",
            "approval": "OPEN",
        }
    return result


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
