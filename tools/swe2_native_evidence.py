# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""SWE.2 native build evidence reconciliation. Read-only artifact analysis."""
import argparse
import csv
import io
import os
import re
import subprocess
import tempfile
from pathlib import Path, PurePosixPath

from evidence_io import (MAX_ARTIFACT_BYTES, atomic_write, checked_output,
                         loads, read_bytes, read_bytes_confined)
from wp01_graph import canonical, digest, graph

ROOT = Path(__file__).resolve().parents[1]
PROFILES = ("companion", "edge", "zonal", "integrated")
EVIDENCE_COMMIT = "b80f37d85b74cbae691521907828b3bb35d6b80a"
EVIDENCE_RUN = 46232649785
BUILD_KINDS = (".config", "zephyr.dts", "zephyr.map")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def safe_path(root, name):
    if isinstance(name, Path):
        path = name
    else:
        require(isinstance(name, str) and name and "\\" not in name, "invalid evidence path")
        rel = PurePosixPath(name)
        require(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix() == name,
                "evidence path outside root")
        path = root.joinpath(*rel.parts)
    resolved = path.resolve()
    require(resolved.is_relative_to(root.resolve()), "evidence path escapes root")
    return resolved


def confined_bytes(root, name):
    return read_bytes_confined(root, safe_path(root, name))


def indexed(rows):
    result = {}
    for row in rows:
        name = row["path"]
        require(name not in result, "duplicate evidence path: " + name)
        require(isinstance(row["sha256"], str) and re.fullmatch(r"[0-9a-f]{64}", row["sha256"]),
                "invalid evidence digest")
        require(type(row["bytes"]) is int and 0 <= row["bytes"] <= MAX_ARTIFACT_BYTES,
                "invalid evidence size")
        result[name] = row
    return result


def verified_bytes(root, record):
    raw = confined_bytes(root, record["path"])
    require(len(raw) == record["bytes"] and digest(raw) == record["sha256"],
            "artifact digest/size mismatch: " + record["path"])
    return raw


def inspect(root, record):
    path = safe_path(root, record["path"])
    if not path.is_file():
        return "NOT_ARCHIVED"
    verified_bytes(root, record)
    return "HASH_MATCH"


def verified_snapshot(root, record, directory, name="verified-artifact"):
    require(isinstance(name, str) and name and Path(name).name == name,
            "invalid snapshot name")
    raw = verified_bytes(root, record)
    target = Path(directory) / name
    atomic_write(target, raw)
    require(read_bytes(target) == raw, "verified snapshot copy mismatch")
    return target


# Repository-local environment must not redirect an explicit source checkout.
GIT_LOCATION_VARS = frozenset({
    "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_COMMON_DIR", "GIT_NAMESPACE",
    "GIT_PREFIX", "GIT_GRAFT_FILE", "GIT_REPLACE_REF_BASE",
    "GIT_CEILING_DIRECTORIES", "GIT_DISCOVERY_ACROSS_FILESYSTEM",
    "GIT_IMPLICIT_WORK_TREE", "GIT_SHALLOW_FILE",
})


def git_environment():
    return {key: value for key, value in os.environ.items()
            if key.upper() not in GIT_LOCATION_VARS}


def git_output(root, *arguments, text=False):
    return checked_output(["git", "--no-replace-objects", "-C", str(root), *arguments],
                          text=text, env=git_environment())


def committed_source(root, expected_commit, relative):
    """Read immutable committed bytes, not a mutable working-tree manifest."""
    require_checkout_revision(root, expected_commit)
    safe_path(root, relative)
    require(":" not in relative, "invalid committed source path")
    data = git_output(root, "cat-file", "blob", expected_commit + ":" + relative)
    require_checkout_revision(root, expected_commit)
    return data


def verified_committed_source(root, expected_commit, record):
    """Consume the same committed bytes that the build provenance describes."""
    raw = committed_source(root, expected_commit, record["path"])
    require(len(raw) == record["bytes"] and digest(raw) == record["sha256"],
            "committed source digest/size mismatch: " + record["path"])
    return raw


def inspect_source(root, record):
    path = safe_path(root, record["path"])
    if not path.is_file():
        return "NOT_ARCHIVED"
    raw = confined_bytes(root, path)
    with tempfile.TemporaryDirectory(prefix="zarc-source-") as temp:
        snapshot = Path(temp) / "source"
        atomic_write(snapshot, raw)
        working_blob = git_output(root, "hash-object", "--path=" + record["path"],
                                  str(snapshot), text=True).strip()
    expected_blob = git_output(root, "rev-parse", "HEAD:" + record["path"],
                               text=True).strip()
    require(working_blob == expected_blob,
            "working source differs from HEAD: " + record["path"])
    committed = git_output(root, "cat-file", "blob", expected_blob)
    require(len(committed) == record["bytes"] and digest(committed) == record["sha256"],
            "source digest/size mismatch: " + record["path"])
    return "HASH_MATCH"


def read_settings(raw):
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8")
    result = {}
    for line in raw.splitlines():
        if line.startswith("CONFIG_") and "=" in line:
            key, value = line.split("=", 1)
        elif line.startswith("# CONFIG_") and line.endswith(" is not set"):
            key, value = line[2:-11], "n"
        else:
            continue
        require(key not in result, "duplicate native setting")
        result[key] = value
    return result


def suite_inventory(raw):
    """Preserve native Twister verdicts; a successful CI job is not execution."""
    require(isinstance(raw, dict) and isinstance(raw.get("testsuites"), list),
            "missing Twister test suite inventory")
    rows = []
    names = set()
    for suite in raw["testsuites"]:
        name = suite.get("name")
        require(isinstance(name, str) and name and name not in names, "missing or duplicate suite identity")
        names.add(name)
        cases = suite.get("testcases", [])
        require(isinstance(cases, list), "invalid case list")
        rows.append({"name": name, "platform": suite.get("platform"),
                     "reported_status": suite.get("status"),
                     "case_status_counts": {status: sum(c.get("status") == status for c in cases)
                                            for status in sorted({str(c.get("status")) for c in cases
                                                                  if c.get("status") is not None})},
                     "cases_without_status": sum(c.get("status") is None for c in cases),
                     "acceptance": "NOT_ASSERTED"})
    require(bool(rows), "empty Twister inventory")
    return rows


def requirement_allocations(requirements, catalog):
    requirement_ids = [row["ID"] for row in requirements]
    require(all(isinstance(rid, str) and rid for rid in requirement_ids), "empty requirement ID")
    require(len(requirement_ids) == len(set(requirement_ids)), "duplicate requirement ID")
    mapped = {}
    components = set()
    for component in catalog["components"]:
        cid = component["id"]
        require(isinstance(cid, str) and cid and cid not in components, "invalid or duplicate component ID")
        components.add(cid)
        for rid in component["requirements"]:
            require(isinstance(rid, str) and rid and rid not in mapped, "invalid or duplicate primary allocation")
            mapped[rid] = cid
    require(len(requirement_ids) == len(mapped) and set(mapped) == set(requirement_ids),
            "missing or duplicate primary allocation")
    return len(requirement_ids), len(mapped)


def require_checkout_revision(root, expected_commit):
    """Bind the source checkout to the archived run, not the current tool revision."""
    require(isinstance(expected_commit, str) and
            re.fullmatch(r"[0-9a-f]{40}", expected_commit) is not None,
            "invalid expected commit")
    top = git_output(root, "rev-parse", "--show-toplevel", text=True).strip()
    require(Path(top).resolve() == Path(root).resolve(), "source checkout is not repository root")
    actual = git_output(root, "rev-parse", "--verify", "HEAD^{commit}", text=True).strip()
    require(actual == expected_commit, "source checkout commit differs from evidence")


def companion_paths(rows, artifacts, expected_commit):
    """Reconcile historical build-relative paths to the same-run checkout inventory."""
    legacy_build_relative = expected_commit in (
        EVIDENCE_COMMIT, "7451942ecb1acea77321b9c547957e5da2a97547",
    )
    result = {}
    for name, row in indexed(rows).items():
        require(isinstance(name, str) and name and "\\" not in name
                and PurePosixPath(name).as_posix() == name
                and not PurePosixPath(name).is_absolute() and ".." not in PurePosixPath(name).parts,
                "invalid companion artifact path")
        kind = PurePosixPath(name).name
        require(kind not in result, "duplicate companion artifact kind")
        # These two collectors used --build twister-out as their path root.
        # Only the exact known historical revisions permit this translation.
        if legacy_build_relative and name not in artifacts:
            name = "twister-out/" + name
        require(name in artifacts, "companion artifact not in build provenance")
        require(all(row[k] == artifacts[name][k] for k in ("sha256", "bytes")),
                "companion artifact provenance mismatch")
        result[kind] = name
    require(set(result) == set(BUILD_KINDS) | {"zephyr.elf"},
            "incomplete companion provenance")
    require(len({PurePosixPath(name).parent for name in result.values()}) == 1,
            "companion artifacts from different builds")
    return result


def report(root, archive, expected_commit):
    require_checkout_revision(root, expected_commit)
    build = loads(read_bytes_confined(archive, "native-build-evidence.json"))
    companion = loads(read_bytes_confined(archive, "companion-build-inventory.json"))
    require(build["commit"] == companion["commit"] == expected_commit, "wrong CI commit")
    require(build["tracked_source_clean"] is True, "dirty evidence checkout")
    require(companion["status"] == "BUILD_INVENTORY_ONLY_NOT_ADMITTED", "wrong inventory scope")
    source = indexed(build["source"])
    artifacts = indexed(build["build_artifacts"])
    required_sources = [
        "platform/zephyr/runtime/CMakeLists.txt",
        "platform/zephyr/runtime/Kconfig",
        "platform/zephyr/runtime/prj.conf",
        "platform/zephyr/runtime/src/main.c",
        "platform/zephyr/runtime/src/provider_fixture.c",
        "platform/zephyr/adapters/observation_bus.c",
        "tools/target_manifest.py",
    ] + ["config/targets/native-sim-" + p + ".json" for p in PROFILES]
    for path in required_sources:
        require(path in source and inspect_source(root, source[path]) == "HASH_MATCH",
                "reviewed native source differs from evidence: " + path)
    companion_records = companion_paths(companion["artifacts"], artifacts, expected_commit)
    archive_status = {name: inspect(archive, row) for name, row in artifacts.items()
                      if PurePosixPath(name).name in BUILD_KINDS}
    twister_path = "twister-out/twister.json"
    require(twister_path in artifacts, "Twister result not recorded")
    twister_status = inspect(archive, artifacts[twister_path])
    suites = suite_inventory(loads(verified_bytes(archive, artifacts[twister_path]))) if twister_status == "HASH_MATCH" else []
    profiles = []
    for profile in PROFILES:
        manifest_path = f"config/targets/native-sim-{profile}.json"
        manifest = loads(verified_committed_source(root, expected_commit, source[manifest_path]))
        matching = []
        for name, status in archive_status.items():
            if PurePosixPath(name).name != ".config" or status != "HASH_MATCH":
                continue
            cfg = verified_bytes(archive, artifacts[name])
            if read_settings(cfg).get(
                    "CONFIG_ZARC_REFERENCE_PROFILE") == '"' + profile + '"':
                matching.append(name)
        require(len(matching) <= 1, "ambiguous profile config: " + profile)
        row = {"profile": profile, "configuration": "UNRESOLVED_CONFIG_NOT_ARCHIVED",
               "native_graph": "NOT_ADMITTED", "artifact_records": {},
               "candidate_graph": graph(manifest)}
        if matching:
            name = matching[0]
            folder = PurePosixPath(name).parent
            row["artifact_records"] = {
                kind: archive_status.get((folder / kind).as_posix(), "NOT_RECORDED")
                for kind in BUILD_KINDS}
            try:
                row["candidate_graph"] = graph(manifest, verified_bytes(archive, artifacts[name]))
                row["configuration"] = "SUPPLIED_RESOLVED_FEATURES_MATCH"
            except ValueError as error:
                row["configuration"] = "CONFLICT_REVIEW_REQUIRED"
                row["conflict"] = str(error)
        if profile == "companion":
            row["companion_provenance"] = {
                kind: {"path": name, "archive": inspect(archive, artifacts[name])}
                for kind, name in sorted(companion_records.items())}
        profiles.append(row)
    # Allocation inputs belong to the same exact evidence revision, not the
    # analyzer or mutable checkout. Do not silently substitute newer records.
    raw_requirements = committed_source(root, expected_commit,
                                        "docs/architecture/12-Requirements-Verification.csv")
    requirements = list(csv.DictReader(io.StringIO(raw_requirements.decode("utf-8"), newline="")))
    catalog = loads(committed_source(root, expected_commit,
                                     "docs/realization/component-catalog.json"))
    requirement_count, allocation_count = requirement_allocations(requirements, catalog)
    require_checkout_revision(root, expected_commit)
    return {"status": "SWE2_EVIDENCE_REVIEW_NOT_ADMITTED",
            "evidence_commit": expected_commit, "source_files_hash_matched": required_sources,
            "requirements": requirement_count, "primary_allocations": allocation_count,
            "native_build_artifact_counts": {s: list(archive_status.values()).count(s)
                                              for s in ("HASH_MATCH", "NOT_ARCHIVED")},
            "profiles": profiles, "twister_results_archive": twister_status,
            "twister_suite_inventory": suites, "companion_reported_settings": companion["resolved_settings"],
            "companion_reported_elf_sections": companion["elf_sections"],
            "companion_reported_symbols": companion["elf_symbols"],
            "gates": {"A01": "OPEN", "A02": "BLOCKED", "A03": "BLOCKED",
                      "A04": "BLOCKED", "A05": "BLOCKED", "A06": "OPEN", "A07": "OPEN"},
            "limitations": ["Archived files checked against same-run hashes, not independent qualification.",
                            "No full resolved graph, actual runtime inventory, physical timing or RAM verdict.",
                            "No authorization to mark requirement acceptance or close SWE.2."]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--expected-commit", default=EVIDENCE_COMMIT)
    parser.add_argument("--source-root", type=Path, default=ROOT,
                        help="checkout of the exact evidence commit (not the analyzer)")
    args = parser.parse_args()
    try:
        require(re.fullmatch(r"[0-9a-f]{40}", args.expected_commit) is not None, "invalid expected commit")
        result = report(args.source_root.resolve(), args.archive, args.expected_commit)
        atomic_write(args.out, canonical(result))
        print(canonical({k: v for k, v in result.items() if k not in
                        ("profiles", "companion_reported_elf_sections")}).decode("utf-8"), end="")
        for row in result["profiles"]:
            print(row["profile"], row["configuration"])
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, "Rejected: " + str(error) + "\n")


if __name__ == "__main__":
    main()
