# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Validate the frozen Z12 baseline and its derived records without admitting acceptance."""
import csv
import hashlib
import json
import re
import subprocess
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
ARCH = ROOT / "docs/architecture"
BASELINE_TAG = "requirements-v1.0.0"
BASELINE_COMMIT = "f0ba658a7eab25bd46f705deddf9e4dcb538dbbd"
PUBLISHED_V11_TAG = "requirements-v1.1.0"
PUBLISHED_V11_COMMIT = "c0bd2c392af986df052a8f0bfbf2a965702c7801"
PUBLISHED_V11_Z12_BLOB = "3ebd800832cac2aeadb9ca9cf850669ecf15ebb2"
SUCCESSOR_VERSION = "1.2.0"
SUCCESSOR_TAG = f"requirements-v{SUCCESSOR_VERSION}"
SUCCESSOR_Z12_BLOB = "e50427151cd53c6fd3b8e3946f59348dea979cde"
REQUIREMENT_FIELDS = [
    "ID", "Parent", "Profiles", "Requirement", "Design_ref", "Verification_ID", "Method",
    "Acceptance", "Gate", "Owner", "Status", "Evidence",
]
ALLOCATION_FIELDS = [
    "Requirement", "Design", "Responsible role", "Implementation unit", "Acceptance condition",
    "Host-based verification work product", "Final evidence environment", "Verification ID", "Status",
]
TRACE_FIELDS = [
    "Requirement", "Design", "Verification", "Method", "Acceptance", "Candidate_code",
    "Candidate_tests", "Status", "Open_evidence",
]
FINDING_FIELDS = [
    "ID", "Severity", "Area", "Finding", "Basis", "Disposition_ref", "Requirement_suffixes",
    "Document_status", "Residual_evidence",
]
OBJECTIVES = {
    "SYS": "OBJ-SYS", "ASR": "OBJ-ASR", "RT": "OBJ-RT", "CON": "OBJ-CON", "NET": "OBJ-NET",
    "HOST": "OBJ-HOST", "PL": "OBJ-PL", "SVC": "OBJ-SVC", "VER": "OBJ-VER", "ADOPT": "OBJ-SUP",
    "SUP": "OBJ-SUP",
}
GATES = {f"G{index}" for index in range(6)}
MANIFEST_FIELDS = {
    "schema", "baseline", "version", "release_type", "decision", "approval_scope", "author", "date",
    "canonical_register", "requirements", "acceptance_not_run", "initial_open_trace",
    "applicability_expressions", "diagrams", "controlled_files", "initial_snapshot", "external_admission",
}
INITIAL_PATHS = {
    "LICENSE", "README.md", "docs/REQUIREMENT-TRACE.csv",
    "docs/architecture/realization/17-Development-Allocation.csv",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def expect_keys(value, required, context):
    require(isinstance(value, dict), context + " must be an object")
    missing = set(required) - set(value)
    unknown = set(value) - set(required)
    require(not missing, context + " missing fields: " + ", ".join(sorted(missing)))
    require(not unknown, context + " unknown fields: " + ", ".join(sorted(unknown)))


def safe_path(root, relative):
    require(isinstance(relative, str) and relative and "\\" not in relative,
            "path must be a repository-relative POSIX string: " + repr(relative))
    pure = PurePosixPath(relative)
    require(not pure.is_absolute() and ".." not in pure.parts and pure.as_posix() == relative,
            "path escapes repository: " + relative)
    resolved_root = root.resolve()
    path = (resolved_root / pure).resolve()
    require(path.is_relative_to(resolved_root), "path escapes repository: " + relative)
    require(path.is_file(), "missing file: " + relative)
    return path


def load_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "duplicate JSON field: " + key)
            result[key] = value
        return result

    def nonfinite(value):
        raise ValueError("nonfinite JSON number: " + value)

    try:
        return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique,
                          parse_constant=nonfinite)
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise ValueError("invalid JSON: " + str(path)) from error


def read_csv(path, fields, key):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        require(reader.fieldnames == fields, "CSV schema: " + str(path))
        rows = list(reader)
    require(bool(rows), "empty CSV: " + str(path))
    require(all(None not in row and None not in row.values() for row in rows), "CSV row width: " + str(path))
    values = [row[key] for row in rows]
    require(len(values) == len(set(values)), "duplicate CSV key: " + key)
    return rows


def unique(rows, key):
    values = [row[key] for row in rows]
    require(len(values) == len(set(values)), "duplicate CSV key: " + key)
    return set(values)


def validate_requirement_rows(rows):
    identifiers = unique(rows, "ID")
    require(len(rows) == 267, "canonical requirement count")
    require(all(re.fullmatch(r"ZARC-[A-Z]+-\d{3}", rid) for rid in identifiers), "requirement identifier vocabulary")
    unique(rows, "Verification_ID")
    for row in rows:
        rid = row["ID"]
        require(all(isinstance(value, str) and value.strip() for value in row.values()), "empty canonical field: " + rid)
        match = re.fullmatch(r"ZARC-([A-Z]+)-\d{3}", rid)
        require(match is not None and match.group(1) in OBJECTIVES, "unknown requirement area: " + rid)
        expected_parents = ({"OBJ-PL", "OBJ-CON", "OBJ-VER", "OBJ-ASR", "OBJ-SUP"}
                            if match.group(1) == "ADOPT" else {OBJECTIVES[match.group(1)]})
        require(row["Parent"] in expected_parents, "objective/ID mismatch: " + rid)
        require(row["Gate"] in GATES, "unknown gate: " + rid)
        require(row["Status"] == "BASELINED", "canonical status: " + rid)
        require(row["Evidence"] == "NOT RUN", "canonical acceptance evidence: " + rid)
        require("shall" in row["Requirement"].casefold(), "requirement lacks shall: " + rid)
    statements = [" ".join(row["Requirement"].casefold().split()) for row in rows]
    require(len(set(statements)) == len(statements), "duplicate requirement statement")
    return identifiers


def validate_live_trace_row(root, row):
    """Live candidate references may evolve; acceptance remains OPEN."""
    rid = row["Requirement"]
    require(row["Status"] == "OPEN" and bool(row["Open_evidence"].strip()),
            "trace acceptance state: " + rid)
    for field in ("Candidate_code", "Candidate_tests"):
        value = row[field]
        if not value:
            continue
        paths = value.split(";")
        require(all(paths) and len(paths) == len(set(paths)),
                "empty or duplicate candidate path: " + rid)
        for relative in paths:
            require(":" not in relative, "candidate path must be relative: " + rid)
            safe_path(root, relative)


def validate_derived_registers(root, identifiers):
    allocation = read_csv(safe_path(root, "docs/architecture/realization/17-Development-Allocation.csv"),
                          ALLOCATION_FIELDS, "Requirement")
    trace = read_csv(safe_path(root, "docs/REQUIREMENT-TRACE.csv"), TRACE_FIELDS, "Requirement")
    findings = read_csv(safe_path(root, "docs/architecture/15-Review-Findings.csv"), FINDING_FIELDS, "ID")
    require(len(allocation) == len(trace) == len(identifiers), "derived register count")
    require(unique(allocation, "Requirement") == unique(trace, "Requirement") == identifiers,
            "derived requirement coverage")
    canonical = {row["ID"]: row for row in read_csv(
        safe_path(root, "docs/architecture/12-Requirements-Verification.csv"), REQUIREMENT_FIELDS, "ID")}
    for row in allocation:
        requirement = canonical[row["Requirement"]]
        require(all(value.strip() for value in row.values()), "empty allocation field: " + row["Requirement"])
        require(row["Status"] == "Architecture proposed; acceptance OPEN", "allocation acceptance state")
        require((row["Design"], row["Responsible role"], row["Acceptance condition"], row["Verification ID"]) == (
            requirement["Design_ref"], requirement["Owner"], requirement["Acceptance"], requirement["Verification_ID"]
        ), "allocation/canonical mismatch: " + row["Requirement"])
    open_count = 0
    for row in trace:
        requirement = canonical[row["Requirement"]]
        require(all(value.strip() for key, value in row.items() if key not in {"Candidate_code", "Candidate_tests"}),
                "empty trace field: " + row["Requirement"])
        validate_live_trace_row(root, row)
        require((row["Design"], row["Verification"], row["Method"], row["Acceptance"]) == (
            requirement["Design_ref"], requirement["Verification_ID"], requirement["Method"], requirement["Acceptance"]
        ), "trace/canonical mismatch: " + row["Requirement"])
        open_count += 1
    for finding in findings:
        require(all(value.strip() for value in finding.values()), "empty finding field: " + finding["ID"])
        suffixes = finding["Requirement_suffixes"].split(";")
        require(bool(suffixes) and all("ZARC-" + suffix in identifiers for suffix in suffixes),
                "finding requirement reference: " + finding["ID"])
    return len(allocation), open_count, len(findings)


def validate_predicates(root, requirements):
    selection = safe_path(root, "docs/architecture/09-Verification-Engineering.md").read_text(encoding="utf-8")
    predicates = re.findall(r"(?m)^\| `([^`]+)` \|", selection)
    require(len(predicates) == len(set(predicates)), "duplicate applicability predicate")
    require(set(predicates) == {row["Profiles"] for row in requirements}, "applicability predicate coverage")
    return len(predicates)


def git_blob(root, commit, path):
    safe_path(root, path)
    try:
        return subprocess.check_output(
            ["git", "-C", str(root), "rev-parse", "--verify", commit + ":" + path],
            text=True, stderr=subprocess.PIPE,
        ).strip()
    except subprocess.CalledProcessError as error:
        raise ValueError("historical file missing: " + commit + ":" + path) from error


def validate_canonical_identity(root, manifest):
    path = "docs/architecture/12-Requirements-Verification.csv"
    baseline = manifest["baseline"]
    require(baseline in {BASELINE_TAG, PUBLISHED_V11_TAG, SUCCESSOR_TAG}, "unknown baseline identity")
    expected = (SUCCESSOR_Z12_BLOB if baseline == SUCCESSOR_TAG else
                PUBLISHED_V11_Z12_BLOB if baseline == PUBLISHED_V11_TAG else
                git_blob(root, BASELINE_COMMIT, path))
    data = safe_path(root, path).read_bytes()
    actual = hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()
    require(actual == expected, "canonical requirements differ from approved scope: " + path)


def validate_manifest(root, manifest, requirement_count, predicate_count, diagram_count, open_trace_count):
    expect_keys(manifest, MANIFEST_FIELDS, "baseline manifest")
    versions = {BASELINE_TAG: "1.0.0", PUBLISHED_V11_TAG: "1.1.0", SUCCESSOR_TAG: SUCCESSOR_VERSION}
    baseline = manifest["baseline"]
    require(baseline in versions, "baseline metadata: baseline")
    expected_metadata = {
        "schema": 1, "baseline": baseline,
        "version": versions[baseline], "release_type": "requirements_only",
        "decision": "FROZEN_FOR_INTERNAL_DEVELOPMENT",
        "canonical_register": "docs/architecture/12-Requirements-Verification.csv",
        "requirements": requirement_count, "acceptance_not_run": requirement_count,
        "initial_open_trace": open_trace_count, "applicability_expressions": predicate_count,
        "diagrams": diagram_count, "external_admission": "OPEN",
    }
    for field, expected in expected_metadata.items():
        require(type(manifest[field]) is type(expected) and manifest[field] == expected,
                "baseline metadata: " + field)
    for field in ("approval_scope", "author", "date"):
        require(isinstance(manifest[field], str) and manifest[field].strip(), "baseline metadata: " + field)
    try:
        tagged_commit = subprocess.check_output(
            ["git", "-C", str(root), "rev-parse", "--verify", BASELINE_TAG + "^{commit}"],
            text=True, stderr=subprocess.PIPE,
        ).strip()
    except subprocess.CalledProcessError as error:
        raise ValueError("baseline tag missing: " + BASELINE_TAG) from error
    require(tagged_commit == BASELINE_COMMIT, "baseline tag moved: " + BASELINE_TAG)
    if baseline != BASELINE_TAG:
        try:
            predecessor = subprocess.check_output(
                ["git", "-C", str(root), "rev-parse", "--verify", PUBLISHED_V11_TAG + "^{commit}"],
                text=True, stderr=subprocess.PIPE,
            ).strip()
        except subprocess.CalledProcessError as error:
            raise ValueError("baseline tag missing: " + PUBLISHED_V11_TAG) from error
        require(predecessor == PUBLISHED_V11_COMMIT, "baseline tag moved: " + PUBLISHED_V11_TAG)
        require(git_blob(root, predecessor, "docs/architecture/12-Requirements-Verification.csv") == PUBLISHED_V11_Z12_BLOB,
                "published predecessor Z12 identity differs")

    controlled = manifest["controlled_files"]
    require(isinstance(controlled, list) and controlled, "controlled file inventory")
    controlled_paths = set()
    for item in controlled:
        expect_keys(item, {"path", "git_blob_sha"}, "controlled file")
        path = item["path"]
        safe_path(root, path)
        require(path.startswith("docs/architecture/") and path not in controlled_paths,
                "unknown or duplicate controlled file: " + str(path))
        require(re.fullmatch(r"[0-9a-f]{40}", item["git_blob_sha"]), "controlled blob identity: " + path)
        controlled_paths.add(path)
    architecture_root = safe_path(root, "docs/architecture/00-README.md").parent
    actual_paths = {path.relative_to(root.resolve()).as_posix() for path in architecture_root.rglob("*") if path.is_file()}
    actual_paths -= {"docs/architecture/BASELINE.json",
                     "docs/architecture/realization/17-Development-Allocation.csv"}
    require(controlled_paths == actual_paths, "controlled file set differs")
    for item in controlled:
        path = safe_path(root, item["path"])
        data = path.read_bytes()
        identity = hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()
        require(identity == item["git_blob_sha"], "controlled file changed: " + item["path"])

    snapshot = manifest["initial_snapshot"]
    require(isinstance(snapshot, list), "initial snapshot inventory")
    snapshot_paths = set()
    for item in snapshot:
        expect_keys(item, {"path", "git_blob_sha"}, "initial snapshot file")
        path = item["path"]
        require(path in INITIAL_PATHS and path not in snapshot_paths, "unknown or duplicate initial snapshot: " + str(path))
        safe_path(root, path)
        require(re.fullmatch(r"[0-9a-f]{40}", item["git_blob_sha"]), "initial snapshot blob identity: " + path)
        require(git_blob(root, BASELINE_COMMIT, path) == item["git_blob_sha"],
                "initial snapshot differs from frozen tag: " + path)
        snapshot_paths.add(path)
    require(snapshot_paths == INITIAL_PATHS, "initial snapshot set")
    return len(controlled_paths)


def validate_configuration_json(root):
    for relative in ("CMakePresets.json", "ZARC.code-workspace", ".vscode/tasks.json"):
        value = load_json(safe_path(root, relative))
        require(isinstance(value, dict), "configuration JSON must be an object: " + relative)


def validate(root=ROOT):
    root = root.resolve()
    requirements = read_csv(safe_path(root, "docs/architecture/12-Requirements-Verification.csv"),
                            REQUIREMENT_FIELDS, "ID")
    identifiers = validate_requirement_rows(requirements)
    allocation_count, open_trace_count, finding_count = validate_derived_registers(root, identifiers)
    predicate_count = validate_predicates(root, requirements)
    diagram_count = len(list((root / "docs/architecture/diagrams").glob("*.mmd")))
    manifest = load_json(safe_path(root, "docs/architecture/BASELINE.json"))
    controlled_count = validate_manifest(
        root, manifest, len(requirements), predicate_count, diagram_count, open_trace_count)
    validate_canonical_identity(root, manifest)
    validate_configuration_json(root)
    return {
        "requirements": len(requirements), "allocations": allocation_count, "open_traces": open_trace_count,
        "findings": finding_count, "applicability_expressions": predicate_count, "diagrams": diagram_count,
        "controlled_files": controlled_count, "initial_snapshot_files": len(manifest["initial_snapshot"]),
    }


def main():
    result = validate()
    print("PASS: {requirements} requirements, {allocations} allocations, {findings} findings, "
          "{applicability_expressions} applicability expressions; {controlled_files} controlled identities, "
          "{initial_snapshot_files} frozen snapshot files and derived records synchronized".format(**result))


if __name__ == "__main__":
    main()
