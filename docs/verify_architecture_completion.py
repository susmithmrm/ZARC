# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Validate detailed architecture coverage without admitting a configuration."""
import argparse
import csv
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DETAIL = ROOT / "docs/detailed-design"
REAL = ROOT / "docs/realization"
ARCH = ROOT / "docs/architecture"
EXPECTED_GATES = {
    "A01": "OPEN", "A02": "BLOCKED", "A03": "BLOCKED", "A04": "BLOCKED",
    "A05": "BLOCKED", "A06": "OPEN", "A07": "OPEN",
}
EXPECTED_TAGS = {
    "requirements-v1.0.0": "f0ba658a7eab25bd46f705deddf9e4dcb538dbbd",
    "architecture-v1.0.0": "0a43c27152f935461a81a45b8d492e35f2b7057c",
}
EVIDENCE_CLASSES = (
    "OBSERVED_IMPLEMENTATION", "PROPOSED_DESIGN", "APPROVED_ALLOCATION", "OPEN_EXTERNAL",
)
REFERENCE_PATTERNS = tuple([f"P{i:02d}" for i in range(1, 10)] +
                           [f"R{i:02d}" for i in range(1, 10)])


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "duplicate JSON field: " + key)
            result[key] = value
        return result
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def load_csv(path, key):
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    require(all(None not in row and None not in row.values() for row in rows), str(path))
    result = {row[key]: row for row in rows}
    require(len(result) == len(rows), "duplicate CSV key: " + str(path))
    return result


def safe_path(root, relative):
    path = (root / relative).resolve()
    require(path.is_relative_to(root.resolve()), "path escapes repository: " + relative)
    require(path.is_file(), "missing file: " + relative)
    return path


def git(root, *arguments):
    return subprocess.check_output(
        ["git", "-C", str(root), *arguments], text=True, stderr=subprocess.PIPE,
    ).strip()


def blob(root, path):
    return git(root, "hash-object", "--path=" + path, str(safe_path(root, path)))


def historical_blob(root, commit, path):
    data = subprocess.check_output(
        ["git", "-C", str(root), "cat-file", "blob", commit + ":" + path],
    )
    if b"\0" not in data:
        data = data.replace(b"\r\n", b"\n")
    return subprocess.check_output(
        ["git", "-C", str(root), "hash-object", "--stdin"], input=data,
    ).decode("ascii").strip()


def normalize_declaration(value):
    return re.sub(r"\s+", "", value)


def validate_package_document(text, requirement_ids, interface_ids, supporting_interface_ids=()):
    declared_requirements = set(re.findall(r"\bZARC-[A-Z]+-\d{3}\b", text))
    missing_requirements = set(requirement_ids) - declared_requirements
    require(not missing_requirements,
            "package document requirement coverage: " + ", ".join(sorted(missing_requirements)))
    declared_interfaces = set(re.findall(r"\bI(?:0[1-9]|1[0-8])\b", text))
    missing_interfaces = set(interface_ids) - declared_interfaces
    require(not missing_interfaces,
            "package document primary interface coverage: " + ", ".join(sorted(missing_interfaces)))
    missing_supporting = set(supporting_interface_ids) - declared_interfaces
    require(not missing_supporting,
            "package document supporting interface coverage: " + ", ".join(sorted(missing_supporting)))
    for evidence_class in EVIDENCE_CLASSES:
        require(evidence_class in text, "package document evidence class: " + evidence_class)
    return len(declared_requirements & set(requirement_ids)), len(declared_interfaces & set(interface_ids))


def validate_reference_patterns(text):
    declared = set(re.findall(r"\b[PR]\d{2}\b", text))
    missing = set(REFERENCE_PATTERNS) - declared
    require(not missing, "reference pattern coverage: " + ", ".join(sorted(missing)))
    return len(declared & set(REFERENCE_PATTERNS))


def public_declarations(path):
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    text = re.sub(r"//[^\n]*", "", text)
    text = re.sub(r"(?m)^\s*#.*$", "", text)
    pattern = re.compile(
        r"(?ms)^[ \t]*(?:bool|void|zarc_[A-Za-z0-9_]+)[ \t\r\n]+"
        r"(zarc_[A-Za-z0-9_]+)[ \t\r\n]*\(([^;{}]*)\)[ \t\r\n]*;"
    )
    result = {}
    for match in pattern.finditer(text):
        name = match.group(1)
        require(name not in result, "duplicate public declaration: " + name)
        result[name] = match.group(0).strip()
    return result


def validate_api(root, api_path, inspected_head):
    api = load_json(api_path)
    require(api.get("schema_version") == 1, "unsupported observed API schema")
    require(api.get("status") == "OBSERVED_IMPLEMENTATION_NOT_APPROVED_ABI", "API status")
    require(api.get("inspected_head") == inspected_head, "API inspected head differs")
    require(api.get("inspection_date") == "2026-11-29", "API inspection date")
    headers = api.get("headers")
    units = api.get("units")
    require(isinstance(headers, list) and isinstance(units, list), "API inventories")
    header_paths = [item.get("path") for item in headers]
    require(len(header_paths) == len(set(header_paths)), "duplicate API header")
    expected_headers = {p.relative_to(root).as_posix() for p in (root / "include/zarc").glob("*.h")}
    require(set(header_paths) == expected_headers, "public header inventory differs")
    unit_paths = [item.get("path") for item in units]
    require(len(unit_paths) == len(set(unit_paths)), "duplicate API unit")
    expected_units = {p.relative_to(root).as_posix() for p in (root / "src").glob("*.c")}
    require(set(unit_paths) == expected_units, "public source unit inventory differs")
    for item in headers + units:
        path = item.get("path")
        require(isinstance(path, str) and item.get("blob") == blob(root, path),
                "reviewed API blob changed: " + str(path))
    symbols = {}
    for header in headers:
        path = header["path"]
        declared = public_declarations(safe_path(root, path))
        listed = header.get("symbols")
        require(isinstance(listed, list), "missing API symbols: " + path)
        names = [item.get("name") for item in listed]
        require(len(names) == len(set(names)) and set(names) == set(declared),
                "public symbol inventory differs: " + path)
        for symbol in listed:
            name = symbol["name"]
            require(name not in symbols, "duplicate public symbol: " + name)
            require(normalize_declaration(symbol.get("declaration", "")) ==
                    normalize_declaration(declared[name]), "declaration differs: " + name)
            for field in ("return_type", "source_unit", "summary", "preconditions", "outputs",
                          "state_effects", "error_semantics", "caller_context", "reentrancy",
                          "ownership_lifetime", "capacity_or_time_contract"):
                require(isinstance(symbol.get(field), str) and symbol[field].strip(),
                        "missing API contract field: " + name + " " + field)
            evidence = symbol.get("evidence_class")
            require(isinstance(evidence, list) and
                    {"OBSERVED_SOURCE", "GIT_BLOB_IDENTITY"} <= set(evidence), "API evidence class")
            require(symbol["source_unit"] in unit_paths, "unknown API source unit: " + name)
            tests = symbol.get("tests")
            require(isinstance(tests, list), "missing candidate tests: " + name)
            for test in tests:
                safe_path(root, test)
            if not tests:
                require(bool(symbol.get("verification_gap")), "missing verification gap: " + name)
            symbols[name] = symbol
    require(api.get("counts") == {
        "headers": len(header_paths), "units": len(unit_paths), "symbols": len(symbols),
    }, "API inventory counts")
    return len(header_paths), len(unit_paths), len(symbols)


def validate_source(root, observation, catalog):
    commit = observation.get("commit")
    require(isinstance(commit, str) and re.fullmatch(r"[0-9a-f]{40}", commit), "source commit")
    try:
        resolved_commit = git(root, "rev-parse", "--verify", commit + "^{commit}")
    except subprocess.CalledProcessError:
        resolved_commit = None
    require(resolved_commit == commit, "source commit missing")
    roots = observation.get("tracked_roots")
    require(roots == ["src", "include", "host", "platform", "interfaces", "apps", "config"],
            "source observation roots")
    raw = subprocess.check_output(["git", "-C", str(root), "ls-tree", "-rz", commit, "--", *roots])
    expected = {}
    for record in raw.split(b"\0"):
        if not record:
            continue
        metadata, path = record.split(b"\t", 1)
        _mode, kind, sha = metadata.decode("ascii").split(" ")
        if kind == "blob":
            expected[path.decode("utf-8")] = sha
    raw_current = subprocess.check_output(
        ["git", "-C", str(root), "ls-files", "--cached", "--others", "--exclude-standard", "-z", "--", *roots]
    )
    current = {item.decode("utf-8") for item in raw_current.split(b"\0") if item}
    require(current == set(expected), "reviewed source tree membership changed")
    for path in expected:
        require(historical_blob(root, commit, path) == blob(root, path), "reviewed source changed: " + path)
    candidate_paths = {path for component in catalog["components"] for path in component["candidate_paths"]}
    for path in candidate_paths:
        require(historical_blob(root, commit, path) == blob(root, path), "reviewed catalog candidate changed: " + path)
    return len(expected), len(candidate_paths)


def validate(model, root=ROOT):
    root = root.resolve()
    require(model.get("schema") == 1, "unsupported completion schema")
    require(model.get("status") == "DETAILED_ARCHITECTURE_COMPLETE_FOR_REVIEW_ADMISSION_OPEN",
            "completion status")
    require(model.get("baseline") == "requirements-v1.0.0", "completion baseline")
    require(model.get("logical_baseline") == "architecture-v1.0.0", "logical baseline")
    for tag, expected in EXPECTED_TAGS.items():
        require(git(root, "rev-parse", tag + "^{commit}") == expected, "baseline tag moved: " + tag)
    catalog = load_json(root / "docs/realization/component-catalog.json")
    interfaces = load_json(root / "docs/realization/interface-catalog.json")["interfaces"]
    components = {item["id"]: item for item in catalog["components"]}
    interface_ids = {item["id"] for item in interfaces}
    require(len(components) == len(catalog["components"]) == 28, "component catalog")
    require(len(interface_ids) == len(interfaces) == 18, "interface catalog")
    documents = model.get("documents")
    require(isinstance(documents, list), "missing documents")
    doc_by_id = {item.get("id"): item for item in documents}
    require(len(doc_by_id) == len(documents), "duplicate document")
    for item in documents:
        safe_path(root, item["path"])
        require(item.get("status") and item.get("kind"), "document metadata")
    packages = model.get("packages")
    require(isinstance(packages, list), "missing packages")
    package_by_id = {item.get("id"): item for item in packages}
    require(len(package_by_id) == len(packages), "duplicate package")
    require(set(package_by_id) == {"WP01", "WP02", "WP03", "WP04", "WP05", "WP06"}, "package set")
    assigned = []
    requirement_count = 0
    for package in packages:
        require(package["document"] in doc_by_id, "unknown package document")
        require(package["status"] == "DETAILED_DESIGN_FOR_REVIEW", "package status")
        ids = package.get("components")
        require(isinstance(ids, list) and ids and len(ids) == len(set(ids)), "package components")
        require(set(ids) <= set(components), "unknown package component")
        assigned.extend(ids)
        count = sum(len(components[cid]["requirements"]) for cid in ids)
        require(package.get("requirement_count") == count, "package requirement count: " + package["id"])
        requirement_count += count
    require(len(assigned) == len(set(assigned)) and set(assigned) == set(components),
            "component package coverage")
    require(requirement_count == 267, "detailed requirement coverage")
    coverage = model.get("interfaces")
    require(isinstance(coverage, list), "missing interface coverage")
    covered = {item.get("id"): item for item in coverage}
    require(len(covered) == len(coverage) and set(covered) == interface_ids, "interface package coverage")
    for iid, item in covered.items():
        require(item.get("primary_package") in package_by_id, "unknown primary package: " + iid)
        refs = [item["primary_package"], *item.get("supporting_packages", [])]
        require(refs and all(ref in package_by_id for ref in refs), "unknown interface package: " + iid)
        require(len(refs) == len(set(refs)), "duplicate interface package: " + iid)
        require(item.get("contract_status") == "PROPOSED_DESIGN_OPEN_ALLOCATION", "interface status: " + iid)
        participants = set(next(i for i in interfaces if i["id"] == iid)["participants"])
        package_components = {cid for ref in refs for cid in package_by_id[ref]["components"]}
        require(package_components & participants, "interface has no package participant: " + iid)
    documented_requirements = 0
    documented_interfaces = 0
    package_texts = []
    for package in packages:
        document_path = safe_path(root, doc_by_id[package["document"]]["path"])
        text = document_path.read_text(encoding="utf-8")
        package_texts.append(text)
        requirement_ids = {rid for cid in package["components"] for rid in components[cid]["requirements"]}
        interface_ids = {iid for iid, item in covered.items()
                         if item["primary_package"] == package["id"]}
        supporting_interface_ids = {iid for iid, item in covered.items()
                                    if package["id"] in item.get("supporting_packages", [])}
        package_requirement_count, interface_count = validate_package_document(
            text, requirement_ids, interface_ids, supporting_interface_ids)
        documented_requirements += package_requirement_count
        documented_interfaces += interface_count
    require(documented_requirements == 267, "documented requirement coverage")
    require(documented_interfaces == 18, "documented primary interface coverage")
    documented_reference_patterns = validate_reference_patterns("\n".join(package_texts))
    gates = model.get("admission_gates")
    require(isinstance(gates, list), "missing admission gates")
    gate_status = {item.get("id"): item.get("status") for item in gates}
    require(len(gate_status) == len(gates) and gate_status == EXPECTED_GATES, "admission gate state")
    for item in gates:
        require(item.get("closure_evidence") and item.get("responsible_role"), "gate closure metadata")
    require(model.get("acceptance") == {
        "requirements": 267, "canonical_status": "BASELINED", "canonical_evidence": "NOT RUN",
        "trace_status": "OPEN", "candidate_code_populated": False, "candidate_tests_populated": False,
    }, "acceptance state")
    canonical = load_csv(root / "docs/architecture/12-Requirements-Verification.csv", "ID")
    trace = load_csv(root / "docs/REQUIREMENT-TRACE.csv", "Requirement")
    require(len(canonical) == len(trace) == 267 and set(canonical) == set(trace), "requirement registers")
    catalog_requirements = [rid for component in components.values() for rid in component["requirements"]]
    require(len(catalog_requirements) == len(set(catalog_requirements)) and
            set(catalog_requirements) == set(canonical), "catalog requirement allocation")
    for rid, row in canonical.items():
        require(row["Status"] == "BASELINED" and row["Evidence"] == "NOT RUN", "canonical acceptance: " + rid)
        row = trace[rid]
        require(row["Status"] == "OPEN" and not row["Candidate_code"] and not row["Candidate_tests"],
                "trace acceptance: " + rid)
    deltas = model.get("open_deltas")
    require(isinstance(deltas, list) and deltas, "missing open deltas")
    delta_ids = [item.get("id") for item in deltas]
    require(len(delta_ids) == len(set(delta_ids)), "duplicate open delta")
    for item in deltas:
        require(item.get("status") == "OPEN" and item.get("disposition") and item.get("owner_role"),
                "open delta metadata: " + str(item.get("id")))
        require(item.get("evidence_class") in {"OBSERVED_IMPLEMENTATION", "PROPOSED_DESIGN"},
                "open delta evidence class")
        for path in item.get("sources", []):
            safe_path(root, path)
        require(set(item.get("gates", [])) <= set(EXPECTED_GATES), "unknown delta gate")
    observation = model.get("source_observation")
    require(isinstance(observation, dict) and observation.get("inspection_date") == "2026-11-29",
            "source observation")
    source_files, candidate_files = validate_source(root, observation, catalog)
    api_path = safe_path(root, model["observed_api"]["json"])
    headers, units, symbols = validate_api(root, api_path, observation["commit"])
    require(model["observed_api"]["markdown"] == "docs/detailed-design/OBSERVED-API-BASELINE.md",
            "API Markdown path")
    safe_path(root, model["observed_api"]["markdown"])
    return {
        "packages": len(packages), "components": len(components), "interfaces": len(interfaces),
        "requirements": requirement_count, "public_headers": headers, "source_units": units,
        "public_symbols": symbols, "reviewed_source_files": source_files,
        "reviewed_catalog_candidates": candidate_files, "open_deltas": len(deltas),
        "documented_requirements": documented_requirements,
        "documented_primary_interfaces": documented_interfaces,
        "documented_reference_patterns": documented_reference_patterns,
        "admission": "NOT_ADMITTED", "acceptance": "NOT_RUN",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=Path, default=DETAIL / "architecture-completion.json")
    args = parser.parse_args()
    result = validate(load_json(args.model))
    print("PASS: detailed architecture coverage " + json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
