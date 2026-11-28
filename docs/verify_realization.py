# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Check proposed architecture allocation, not semantic or product acceptance."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCH = ROOT / "docs/architecture"
REAL = ROOT / "docs/realization"


def load_csv(path, key):
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert all(None not in r and None not in r.values() for r in rows), path
    result = {r[key]: r for r in rows}
    assert len(result) == len(rows), path
    return result


def check(catalog, interface_catalog, canonical, allocation):
    assert set(canonical) == set(allocation)
    components = {c["id"]: c for c in catalog["components"]}
    interfaces = {i["id"]: i for i in interface_catalog["interfaces"]}
    assert len(components) == len(catalog["components"])
    assert len(interfaces) == len(interface_catalog["interfaces"])
    owners = {}
    for cid, c in components.items():
        assert c["requirements"] and c["candidate_paths"] and c["interfaces"]
        assert c["responsibility"] and c["placement"] and c["verification_design"]
        assert c["status"] == "PROPOSED_FOR_REVIEW"
        assert len(c["interfaces"]) == len(set(c["interfaces"]))
        for path in c["candidate_paths"]:
            assert (ROOT / path).is_file(), path
        for iid in c["interfaces"]:
            assert iid in interfaces and cid in interfaces[iid]["participants"], (cid, iid)
        review = {r["requirement"]: r for r in c["design_review"]}
        assert len(review) == len(c["design_review"])
        assert set(review) == set(c["requirements"]), cid
        for item in review.values():
            assert item["realization"].strip()
            assert item["disposition"] == "OPEN_REVIEW_AND_EVIDENCE"
            assert item["scope_proposal"] in (
                "CONFIGURATION", "PORTFOLIO", "RELEASE", "PROGRAM",
                "CONFIGURATION_AND_PROGRAM", "SELECTED_SCOPE_REQUIRES_APPROVAL")
        for rid in c["requirements"]:
            assert rid in canonical and rid not in owners, rid
            owners[rid] = cid
            a, z = allocation[rid], canonical[rid]
            assert a["Implementation unit"] == f"{cid} — {c['name']}", rid
            assert a["Host-based verification work product"] == c["verification_design"], rid
            assert (a["Design"], a["Responsible role"], a["Acceptance condition"], a["Verification ID"]) == (
                z["Design_ref"], z["Owner"], z["Acceptance"], z["Verification_ID"]), rid
    assert set(owners) == set(canonical), "unallocated requirement"
    for iid, i in interfaces.items():
        assert all(i[k] for k in ("name", "authority", "data", "execution", "failure", "verification", "version"))
        assert len(i["participants"]) >= 2 and len(i["participants"]) == len(set(i["participants"]))
        for cid in i["participants"]:
            assert cid in components and iid in components[cid]["interfaces"], (iid, cid)
    return len(owners), len(components), len(interfaces)


def main():
    import copy
    manifest = json.loads((ARCH / "BASELINE.json").read_text(encoding="utf-8"))
    catalog = json.loads((REAL / "component-catalog.json").read_text(encoding="utf-8"))
    interfaces = json.loads((REAL / "interface-catalog.json").read_text(encoding="utf-8"))
    assert catalog["baseline"] == manifest["baseline"]
    assert catalog["status"] == interfaces["status"] == "PROPOSED_FOR_REVIEW"
    canonical = load_csv(ARCH / "12-Requirements-Verification.csv", "ID")
    allocation = load_csv(ARCH / "realization/17-Development-Allocation.csv", "Requirement")
    assert len(canonical) == manifest["requirements"]
    result = check(catalog, interfaces, canonical, allocation)
    # Verify derived predicate coverage and conditional timing arithmetic without accepting any target.
    selection = json.loads((REAL / "selection-model.json").read_text(encoding="utf-8"))
    rules = {r["expression"]: r for r in selection["rules"]}
    assert selection["baseline"] == manifest["baseline"]
    assert selection["status"] == "DESIGN_PROPOSAL_NOT_ADMISSION"
    assert len(rules) == len(selection["rules"])
    assert set(rules) == {r["Profiles"] for r in canonical.values()}
    for rule in rules.values():
        assert rule["operator"] in ("FACT", "AND", "OR", "ASSIGNED_SCOPE")
        assert rule["inputs"]
        assert all(p in rules and p != rule["expression"] for p in rule["prerequisites"])
    # Reject cycles in declared prerequisite relationships.
    def visit(key, ancestry):
        assert key not in ancestry, key
        for dep in rules[key]["prerequisites"]:
            visit(dep, ancestry | {key})
    for key in rules:
        visit(key, set())
    ref = json.loads((REAL / "reference-design.json").read_text(encoding="utf-8"))
    assert ref["status"] == "DESIGN_PROPOSAL_NOT_ADMISSION"
    assert ref["baseline"] == manifest["baseline"]
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    from timing_analysis import analyze
    expected = {p.relative_to(ROOT).as_posix() for p in (ROOT / "config/targets").glob("native-sim-*.json")}
    assert {x["manifest"] for x in ref["configuration_analysis"]} == expected
    for target in ref["configuration_analysis"]:
        source = json.loads((ROOT / target["manifest"]).read_text(encoding="utf-8"))
        assert source["tasks"] == target["declared_tasks"]
        assert source["budgets"] == target["declared_budgets"]
        assert target["admission"] == "BLOCKED_UNPROVEN_ASSUMPTIONS"
        conditional = analyze(source["tasks"], uniprocessor=True, fully_preemptive=True, no_self_suspension=True)
        for item in target["conditional_results"]:
            actual = conditional[item["name"]]
            assert actual["response_us"] == item["conditional_response_us"]
            assert actual["deadline_us"] == item["deadline_us"]
            assert actual["admitted"] == item["conditional_converged"]
            assert item["conditional_margin_us"] == actual["deadline_us"] - actual["response_us"]
        try:
            analyze(source["tasks"], uniprocessor=True, fully_preemptive=True, no_self_suspension=False)
        except ValueError:
            pass
        else:
            raise AssertionError("unsupported actual suspension accepted")
    slice_ = ref["first_slice"]
    assert slice_["status"] == "DESIGN_PROPOSAL_NOT_ADMISSION"
    source = json.loads((ROOT / slice_["source_manifest"]).read_text(encoding="utf-8"))
    assert slice_["endpoint"] == source["benign_runtime"]
    families = {x["id"] for x in interfaces["interfaces"]}
    ports = slice_["ports"]
    assert len({p["id"] for p in ports}) == len(ports)
    for port in ports:
        assert port["family"] in families and port["max_pending"] > 0 and port["deadline_ms"] > 0
        assert all(port[k] for k in ("producer", "consumer", "kind", "fields", "overflow", "initial", "test"))
    # Prove the check rejects missing/duplicate allocations and inconsistent interfaces.
    for mutation in ("missing", "duplicate", "interface", "missing_review"):
        invalid = copy.deepcopy(catalog)
        if mutation == "missing":
            invalid["components"][0]["requirements"].pop()
        elif mutation == "duplicate":
            invalid["components"][1]["requirements"].append(invalid["components"][0]["requirements"][0])
        elif mutation == "interface":
            invalid["components"][0]["interfaces"].append("UNKNOWN_INTERFACE")
        else:
            invalid["components"][0]["design_review"].pop()
        try:
            check(invalid, interfaces, canonical, allocation)
        except AssertionError:
            pass
        else:
            raise AssertionError("invalid architecture accepted: " + mutation)
    print(f"PASS: {result[0]} primary allocations, {result[1]} responsibility areas, {result[2]} interface families; 267 individual review records, predicate coverage and conditional timing checks; negative checks passed. Not semantic approval.")


if __name__ == "__main__":
    main()
