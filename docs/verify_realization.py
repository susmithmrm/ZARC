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
    # Prove the check rejects missing/duplicate allocations and inconsistent interfaces.
    for mutation in ("missing", "duplicate", "interface"):
        invalid = copy.deepcopy(catalog)
        if mutation == "missing":
            invalid["components"][0]["requirements"].pop()
        elif mutation == "duplicate":
            invalid["components"][1]["requirements"].append(invalid["components"][0]["requirements"][0])
        else:
            invalid["components"][0]["interfaces"].append("UNKNOWN_INTERFACE")
        try:
            check(invalid, interfaces, canonical, allocation)
        except AssertionError:
            pass
        else:
            raise AssertionError("invalid architecture accepted: " + mutation)
    print(f"PASS: {result[0]} primary allocations, {result[1]} responsibility areas, {result[2]} interface families; negative checks passed. Not semantic approval.")


if __name__ == "__main__":
    main()
