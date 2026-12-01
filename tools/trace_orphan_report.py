# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Advisory reverse-coverage report for requirement/source/test candidate links.

This report reconciles existing planning records. It does not evaluate acceptance,
approve applicability, or treat proposed component candidate paths as authoritative.
"""
import argparse
import csv
import json
import re
from collections import defaultdict
from pathlib import Path


COMPONENT_RE = re.compile(r"^(C\\d{2})\\b")
TRACE_PATH_FIELDS = ("Candidate_code", "Candidate_tests")
INPUT_PATHS = {
    "requirements": "docs/architecture/12-Requirements-Verification.csv",
    "allocations": "docs/architecture/realization/17-Development-Allocation.csv",
    "trace": "docs/REQUIREMENT-TRACE.csv",
    "component_catalog": "docs/realization/component-catalog.json",
}


def _index(rows, key, kind, findings):
    indexed = {}
    for row in rows:
        item = row.get(key, "")
        if not item:
            findings.append({
                "code": "EMPTY_RECORD_ID",
                "classification": "UNCERTAIN",
                "record_type": kind,
                "detail": f"{kind} record has no {key}.",
            })
        elif item in indexed:
            findings.append({
                "code": "DUPLICATE_RECORD_ID",
                "classification": "UNCERTAIN",
                "record_type": kind,
                "requirement": item,
                "detail": f"{kind} contains more than one record for this ID.",
            })
        else:
            indexed[item] = row
    return indexed


def _paths(value):
    return [part.strip() for part in value.split(";") if part.strip()]


def build_report(requirements, allocations, trace, component_catalog):
    """Build findings without promoting evidence or rejecting uncertain links."""
    findings = []
    requirement_rows = _index(requirements, "ID", "Z12", findings)
    allocation_rows = _index(allocations, "Requirement", "allocation", findings)
    trace_rows = _index(trace, "Requirement", "trace", findings)

    components = {}
    catalog_component_by_requirement = defaultdict(list)
    for component in component_catalog.get("components", []):
        cid = component.get("id", "")
        if not cid or cid in components:
            findings.append({
                "code": "INVALID_COMPONENT_ID",
                "classification": "UNCERTAIN",
                "component": cid or None,
                "detail": "Component catalog ID is missing or duplicated.",
            })
            continue
        paths = component.get("candidate_paths", [])
        reqs = component.get("requirements", [])
        components[cid] = {
            "candidate_paths": set(path for path in paths if isinstance(path, str)),
            "requirements": set(reqs) if isinstance(reqs, list) else set(),
        }
        for rid in components[cid]["requirements"]:
            catalog_component_by_requirement[rid].append(cid)

    canonical_ids = set(requirement_rows)
    allocation_ids = set(allocation_rows)
    trace_ids = set(trace_rows)
    for code, ids, kind in (
        ("REQUIREMENT_WITHOUT_ALLOCATION", canonical_ids - allocation_ids, "Z12 requirement"),
        ("ALLOCATION_WITHOUT_REQUIREMENT", allocation_ids - canonical_ids, "allocation"),
        ("REQUIREMENT_WITHOUT_TRACE", canonical_ids - trace_ids, "Z12 requirement"),
        ("TRACE_WITHOUT_REQUIREMENT", trace_ids - canonical_ids, "trace"),
    ):
        for rid in sorted(ids):
            findings.append({
                "code": code,
                "classification": "UNCERTAIN",
                "requirement": rid,
                "detail": f"{kind} has no matching record in the paired register.",
            })

    path_coverage = defaultdict(lambda: {"requirements": set(), "fields": set(), "components": set()})
    declared_path_use = defaultdict(set)
    unmapped_sides = []
    for rid in sorted(canonical_ids & allocation_ids & trace_ids):
        allocation = allocation_rows[rid]
        trace_row = trace_rows[rid]
        unit = allocation.get("Implementation unit", "")
        match = COMPONENT_RE.match(unit.strip())
        allocated_component = match.group(1) if match else None
        catalog_components = catalog_component_by_requirement.get(rid, [])

        if not allocated_component:
            findings.append({
                "code": "ALLOCATION_COMPONENT_UNCONFIRMED",
                "classification": "UNCERTAIN",
                "requirement": rid,
                "detail": "Implementation unit does not identify a Cnn component.",
            })
        elif allocated_component not in components:
            findings.append({
                "code": "ALLOCATION_COMPONENT_UNCONFIRMED",
                "classification": "UNCERTAIN",
                "requirement": rid,
                "component": allocated_component,
                "detail": "Allocation names a component absent from the proposed component catalog.",
            })
        elif catalog_components != [allocated_component]:
            findings.append({
                "code": "ALLOCATION_COMPONENT_UNCONFIRMED",
                "classification": "UNCERTAIN",
                "requirement": rid,
                "component": allocated_component,
                "catalog_components": sorted(catalog_components),
                "detail": "Allocation and proposed component catalog do not identify one matching component.",
            })

        expected_paths = components.get(allocated_component, {}).get("candidate_paths", set())
        for field in TRACE_PATH_FIELDS:
            links = _paths(trace_row.get(field, ""))
            if not links:
                unmapped_sides.append({"requirement": rid, "field": field})
                findings.append({
                    "code": "TRACE_SIDE_UNMAPPED",
                    "classification": "UNCERTAIN",
                    "requirement": rid,
                    "component": allocated_component,
                    "field": field,
                    "detail": "No candidate path is recorded for this source/test side.",
                })
            for path in links:
                entry = path_coverage[path]
                entry["requirements"].add(rid)
                entry["fields"].add(field)
                if allocated_component:
                    entry["components"].add(allocated_component)
                declared_path_use[(allocated_component, path)].add(rid)
                if not allocated_component or path not in expected_paths:
                    findings.append({
                        "code": "LINK_COMPONENT_UNCONFIRMED",
                        "classification": "UNCERTAIN",
                        "requirement": rid,
                        "component": allocated_component,
                        "field": field,
                        "path": path,
                        "detail": "Linked path is not listed as a candidate path for the allocated component.",
                    })

    unreferenced_catalog_paths = []
    for cid, component in sorted(components.items()):
        for path in sorted(component["candidate_paths"]):
            if not declared_path_use.get((cid, path)):
                unreferenced_catalog_paths.append({"component": cid, "path": path})
                findings.append({
                    "code": "CATALOG_PATH_UNREFERENCED",
                    "classification": "UNCERTAIN",
                    "component": cid,
                    "path": path,
                    "detail": "Proposed component candidate path has no requirement-specific live trace link in that component.",
                })

    reverse_paths = [
        {
            "path": path,
            "requirements": sorted(info["requirements"]),
            "fields": sorted(info["fields"]),
            "components": sorted(info["components"]),
        }
        for path, info in sorted(path_coverage.items())
    ]
    findings.sort(key=lambda item: (
        item.get("code", ""),
        item.get("requirement", ""),
        item.get("component", ""),
        item.get("path", ""),
        item.get("field", ""),
    ))
    return {
        "scope": "ADVISORY_ONLY_NOT_ACCEPTANCE_EVIDENCE",
        "inputs": INPUT_PATHS,
        "counts": {
            "requirements": len(requirement_rows),
            "allocations": len(allocation_rows),
            "trace_rows": len(trace_rows),
            "candidate_paths": len(reverse_paths),
            "unmapped_requirement_sides": len(unmapped_sides),
            "unreferenced_proposed_component_paths": len(unreferenced_catalog_paths),
            "uncertain_findings": len(findings),
        },
        "path_coverage": reverse_paths,
        "unreferenced_proposed_component_paths": unreferenced_catalog_paths,
        "findings": findings,
    }


def _read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def report_for_root(root):
    root = Path(root)
    requirements = _read_csv(root / INPUT_PATHS["requirements"])
    allocations = _read_csv(root / INPUT_PATHS["allocations"])
    trace = _read_csv(root / INPUT_PATHS["trace"])
    catalog = json.loads((root / INPUT_PATHS["component_catalog"]).read_text(encoding="utf-8"))
    return build_report(requirements, allocations, trace, catalog)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--out", type=Path, help="write JSON to this path instead of stdout")
    args = parser.parse_args()
    rendered = json.dumps(report_for_root(args.root), indent=2, sort_keys=True) + "\\n"
    if args.out:
        args.out.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
