"""Conservative change-impact triage; never waive required tests."""
import argparse
import csv
import json
from pathlib import Path, PurePosixPath
from lab_recording import require, loads

ROOT = Path(__file__).resolve().parents[1]

def read_csv(path):
    with path.open(encoding="utf-8",newline="") as stream:
        return list(csv.DictReader(stream))

def parts(text):
    return set(text.split(";")) if text else set()

def valid_path(path):
    return (isinstance(path,str) and bool(path) and len(path)<=512 and
            not path.startswith("/") and "\\" not in path and
            all(p not in ("",".","..") for p in path.split("/")) and
            str(PurePosixPath(path))==path)

def analyze(requirements, mappings, allocations, paths, changed_ids=()):
    z = {r["ID"]:r for r in requirements}
    m = {r["Requirement_ID"]:r for r in mappings}
    a = {r["Requirement_ID"]:r for r in allocations}
    require(len(z)==len(requirements) and len(m)==len(mappings) and
            len(a)==len(allocations) and set(z)==set(m)==set(a), "trace inventory mismatch")
    require(all(valid_path(p) for p in paths), "invalid repository path")
    require(set(changed_ids)<=set(z), "unknown changed requirement")
    direct=set(changed_ids)
    unknown=[]
    for path in sorted(set(paths)):
        matched={i for i in z if path in
                 (parts(m[i]["Candidate_implementation_paths"]) |
                  parts(a[i]["Design_documents"]))}
        if not matched:
            unknown.append(path)
        direct.update(matched)
    # Upstream objectives and downstream children are candidates for review.
    ancestors={z[i]["Parent"] for i in direct if z[i]["Parent"] in z}
    affected=direct | ancestors
    affected |= {i for i,r in z.items() if r["Parent"] in affected}
    # Unmapped obligations and untraced files prevent a negative impact conclusion.
    unresolved={i for i in z if not m[i]["Candidate_implementation_paths"]} - affected
    if unknown:
        unresolved |= set(z)-affected
    candidates=sorted(affected)
    return {"schema":1,"changed_paths":sorted(set(paths)),"changed_requirements":sorted(set(changed_ids)),
            "direct":sorted(direct),"review_candidates":candidates,
            "unresolved":sorted(unresolved),"untraced_paths":unknown,
            "not_selected_for_review":sorted(set(z)-affected-unresolved),
            "candidate_verification_ids":sorted({z[i]["Verification_ID"] for i in affected}),
            "accepted_evidence_reuse":False,"mandatory_tests_waived":False,
            "gate":"OPEN","limitations":"Path and parent trace only; no proven dependency or evidence applicability."}

def evaluate_reference_cases(requirements, mappings, allocations, cases):
    """Compare proposed review checks with explicitly supplied known-impact sets.

    The caller's classifications are fixtures, not independently approved evidence.
    Require a complete partition of the verification inventory, including unknowns.
    """
    require(type(cases) is list and 0 < len(cases) <= 128, "reference case count")
    universe = {r["Verification_ID"] for r in requirements}
    require(len(universe) == len(requirements) and all(universe), "verification identity")
    seen = set()
    results = []
    fields = {"id", "paths", "changed_requirements", "affected_checks",
              "unaffected_checks", "unknown_checks"}
    def items(value, limit):
        require(type(value) is list and len(value) <= limit and
                all(type(v) is str and 0 < len(v) <= 512 for v in value) and
                len(set(value)) == len(value), "invalid reference inventory")
        return set(value)
    for case in cases:
        require(type(case) is dict and set(case) == fields, "reference case fields")
        key = case["id"]
        require(type(key) is str and 0 < len(key) <= 128 and key not in seen,
                "reference case identity")
        seen.add(key)
        paths = items(case["paths"], 128)
        changed = items(case["changed_requirements"], len(requirements))
        require(bool(paths or changed), "empty reference change")
        affected = items(case["affected_checks"], len(universe))
        unaffected = items(case["unaffected_checks"], len(universe))
        unknown = items(case["unknown_checks"], len(universe))
        require(not (affected & unaffected or affected & unknown or unaffected & unknown)
                and affected | unaffected | unknown == universe, "incomplete reference partition")
        require(bool(affected or unknown), "reference has no affected or uncertain checks")
        triage = analyze(requirements, mappings, allocations, sorted(paths), sorted(changed))
        selected = set(triage["candidate_verification_ids"])
        unresolved = {r["Verification_ID"] for r in requirements
                      if r["ID"] in triage["unresolved"]}
        results.append({
            "id": key, "selected_checks": sorted(selected),
            "missed_affected_checks": sorted(affected - selected),
            "unnecessary_selected_checks": sorted(unaffected & selected),
            "selected_unknown_checks": sorted(unknown & selected),
            "reference_unknown_checks": sorted(unknown),
            "triage_unresolved_checks": sorted(unresolved),
            "unknown_paths": triage["untraced_paths"],
            "missed_affected_not_flagged_unresolved": sorted(affected - selected - unresolved)
        })
    results.sort(key=lambda result: result["id"])
    return {"schema": 1, "classification": "caller-supplied-reference",
            "cases": results,
            "missed_affected_total": sum(len(r["missed_affected_checks"]) for r in results),
            "unnecessary_selected_total": sum(len(r["unnecessary_selected_checks"]) for r in results),
            "reference_unknown_total": sum(len(r["reference_unknown_checks"]) for r in results),
            "independent_reference_approval": "OPEN", "gate": "OPEN",
            "mandatory_tests_waived": False, "accepted_evidence_reuse": False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--path",action="append",default=[])
    p.add_argument("--requirement",action="append",default=[])
    p.add_argument("--reference-cases", type=Path,
                   help="evaluate against a caller-supplied complete reference partition")
    args=p.parse_args()
    require(bool(args.reference_cases) != bool(args.path or args.requirement),
            "choose direct triage or reference cases")
    requirements=read_csv(ROOT/"docs/requirements-v2/Z12.csv")
    mappings=read_csv(ROOT/"requirements/CURRENT-IMPLEMENTATION.csv")
    allocations=read_csv(ROOT/"requirements/IMPLEMENTATION-ALLOCATION.csv")
    if args.reference_cases:
        with args.reference_cases.open("rb") as stream:
            raw=stream.read(1024*1024+1)
        require(0 < len(raw) <= 1024*1024, "reference fixture size")
        result=evaluate_reference_cases(requirements,mappings,allocations,
                                        loads(raw.decode("utf-8")))
    else:
        result=analyze(requirements,mappings,allocations,args.path,args.requirement)
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__=="__main__":
    main()
