"""Conservative change-impact triage; never waive required tests."""
import argparse
import csv
import json
from pathlib import Path, PurePosixPath
from lab_recording import require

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

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--path",action="append",default=[])
    p.add_argument("--requirement",action="append",default=[])
    args=p.parse_args()
    require(bool(args.path or args.requirement),"empty change set")
    result=analyze(read_csv(ROOT/"docs/requirements-v2/Z12.csv"),
                   read_csv(ROOT/"requirements/CURRENT-IMPLEMENTATION.csv"),
                   read_csv(ROOT/"requirements/IMPLEMENTATION-ALLOCATION.csv"),
                   args.path,args.requirement)
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__=="__main__":
    main()
