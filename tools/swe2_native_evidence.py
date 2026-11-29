# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""SWE.2 native build evidence reconciliation. Read-only artifact analysis."""
import argparse
import csv
import re
import subprocess
from pathlib import Path, PurePosixPath

from wp01_graph import canonical, digest, graph, load_json

ROOT = Path(__file__).resolve().parents[1]
PROFILES = ("companion", "edge", "zonal", "integrated")
EVIDENCE_COMMIT = "b80f37d85b74cbae691521907828b3bb35d6b80a"
EVIDENCE_RUN = 46232649785
BUILD_KINDS = (".config", "zephyr.dts", "zephyr.map")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def safe_path(root, name):
    require(isinstance(name, str) and name and "\\" not in name, "invalid evidence path")
    rel = PurePosixPath(name)
    require(not rel.is_absolute() and ".." not in rel.parts, "evidence path outside root")
    path = root.joinpath(*rel.parts)
    require(path.resolve().is_relative_to(root.resolve()), "evidence path escapes root")
    return path


def indexed(rows):
    result = {}
    for row in rows:
        name = row["path"]
        require(name not in result, "duplicate evidence path: " + name)
        require(isinstance(row["sha256"], str) and re.fullmatch(r"[0-9a-f]{64}", row["sha256"]),
                "invalid evidence digest")
        require(type(row["bytes"]) is int and row["bytes"] >= 0, "invalid evidence size")
        result[name] = row
    return result


def inspect(root, record):
    path = safe_path(root, record["path"])
    if not path.is_file():
        return "NOT_ARCHIVED"
    raw = path.read_bytes()
    require(len(raw) == record["bytes"] and digest(raw) == record["sha256"],
            "artifact digest/size mismatch: " + record["path"])
    return "HASH_MATCH"


def inspect_source(root, record, expected_commit):
    path = safe_path(root, record["path"])
    if not path.is_file():
        return "NOT_ARCHIVED"
    require(re.fullmatch(r"[0-9a-f]{40}", expected_commit) is not None,
            "invalid source commit")
    working_blob = subprocess.check_output(
        ["git", "-C", str(root), "hash-object", "--path=" + record["path"], str(path)],
        text=True,
    ).strip()
    expected_blob = subprocess.check_output(
        ["git", "-C", str(root), "rev-parse", expected_commit + ":" + record["path"]],
        text=True,
    ).strip()
    require(working_blob == expected_blob,
            "working source differs from evidence commit: " + record["path"])
    committed = subprocess.check_output(
        ["git", "-C", str(root), "cat-file", "blob", expected_blob],
    )
    require(len(committed) == record["bytes"] and digest(committed) == record["sha256"],
            "source digest/size mismatch: " + record["path"])
    return "HASH_MATCH"


def read_settings(raw):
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
    for suite in raw["testsuites"]:
        name = suite.get("name")
        require(isinstance(name, str) and name, "missing suite identity")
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


def report(root, archive, expected_commit):
    build = load_json(archive / "native-build-evidence.json")
    companion = load_json(archive / "companion-build-inventory.json")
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
        require(path in source and inspect_source(root, source[path], expected_commit) == "HASH_MATCH",
                "reviewed native source differs from evidence: " + path)
    # Cross-check the separately collected companion records against the general
    # provenance inventory. The ELF itself is not uploaded by the native job.
    companion_records = {}
    for row in companion["artifacts"]:
        name = "twister-out/" + row["path"]
        require(PurePosixPath(name).name not in companion_records, "duplicate companion artifact kind")
        require(name in artifacts, "companion artifact not in build provenance")
        require(all(row[k] == artifacts[name][k] for k in ("sha256", "bytes")),
                "companion artifact provenance mismatch")
        companion_records[PurePosixPath(name).name] = name
    require(set(companion_records) == set(BUILD_KINDS) | {"zephyr.elf"},
            "incomplete companion provenance")
    archive_status = {name: inspect(archive, row) for name, row in artifacts.items()
                      if PurePosixPath(name).name in BUILD_KINDS}
    twister_path = "twister-out/twister.json"
    require(twister_path in artifacts, "Twister result not recorded")
    twister_status = inspect(archive, artifacts[twister_path])
    suites = suite_inventory(load_json(safe_path(archive, twister_path))) if twister_status == "HASH_MATCH" else []
    profiles = []
    for profile in PROFILES:
        manifest = load_json(root / f"config/targets/native-sim-{profile}.json")
        matching = []
        for name, status in archive_status.items():
            if PurePosixPath(name).name != ".config" or status != "HASH_MATCH":
                continue
            cfg = safe_path(archive, name)
            if read_settings(cfg.read_text(encoding="utf-8")).get(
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
                row["candidate_graph"] = graph(manifest, safe_path(archive, name))
                row["configuration"] = "SUPPLIED_RESOLVED_FEATURES_MATCH"
            except ValueError as error:
                row["configuration"] = "CONFLICT_REVIEW_REQUIRED"
                row["conflict"] = str(error)
        if profile == "companion":
            row["companion_provenance"] = {
                kind: {"path": name, "archive": inspect(archive, artifacts[name])}
                for kind, name in sorted(companion_records.items())}
        profiles.append(row)
    with (root / "docs/architecture/12-Requirements-Verification.csv").open(
            encoding="utf-8", newline="") as stream:
        requirements = list(csv.DictReader(stream))
    catalog = load_json(root / "docs/realization/component-catalog.json")
    mapped = {}
    for c in catalog["components"]:
        for rid in c["requirements"]:
            require(rid not in mapped, "duplicate primary allocation")
            mapped[rid] = c["id"]
    require(set(mapped) == {r["ID"] for r in requirements}, "missing primary allocation")
    return {"status": "SWE2_EVIDENCE_REVIEW_NOT_ADMITTED",
            "evidence_commit": expected_commit, "source_files_hash_matched": required_sources,
            "requirements": len(requirements), "primary_allocations": len(mapped),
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
    args = parser.parse_args()
    try:
        require(re.fullmatch(r"[0-9a-f]{40}", args.expected_commit) is not None, "invalid expected commit")
        result = report(ROOT, args.archive, args.expected_commit)
        args.out.write_bytes(canonical(result))
        print(canonical({k: v for k, v in result.items() if k not in
                        ("profiles", "companion_reported_elf_sections")}).decode("utf-8"), end="")
        for row in result["profiles"]:
            print(row["profile"], row["configuration"])
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.exit(1, "Rejected: " + str(error) + "\n")


if __name__ == "__main__":
    main()
