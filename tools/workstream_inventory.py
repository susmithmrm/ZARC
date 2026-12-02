# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Partition all candidate obligations into disjoint planning lanes.

The number of lanes is not the number of agents running. No acceptance or workload estimate.
"""
import argparse
import csv
import json
from pathlib import Path
from collections import Counter
from lab_recording import require
from scoped_evidence import canonical,sha
ROOT=Path(__file__).resolve().parents[1]

def read(path):
    with path.open(encoding="utf-8",newline="") as stream:return list(csv.DictReader(stream))

def unique(rows,key):
    result={r[key]:r for r in rows}
    require(len(result)==len(rows) and all(result),"duplicate or empty "+key)
    return result

def plan(requirements,mappings,packages,lane_count=30):
    req=unique(requirements,"ID");maps=unique(mappings,"Requirement_ID");wp=unique(packages,"ID")
    require(set(req)==set(maps),"requirement mapping coverage")
    require(type(lane_count) is int and len(wp)<=lane_count<=len(req),"lane count")
    groups={}
    for k,p in sorted(wp.items()):
        assigned=sorted(i for i,m in maps.items() if m["Work_package"]==k)
        require(assigned and set(assigned)==set(p["Requirement_IDs"].split(";")),"work package inventory")
        groups[k]=[assigned]
    require(set(i for lanes in groups.values() for lane in lanes for i in lane)==set(req),"unassigned requirements")
    # Prefer splitting the largest lane by unmapped count, then total count.
    # This is deterministic balancing, not a dependency, effort or criticality estimate.
    while sum(map(len,groups.values()))<lane_count:
        candidates=[(sum(maps[i]["Mapping_status"]=="UNMAPPED" for i in lane),len(lane),k,j)
                    for k,lanes in groups.items() for j,lane in enumerate(lanes) if len(lane)>1]
        require(bool(candidates),"cannot split")
        _,_,k,j=max(candidates)
        lane=groups[k][j];at=(len(lane)+1)//2
        groups[k][j:j+1]=[lane[:at],lane[at:]]
    lanes=[]
    for k,group in sorted(groups.items()):
        p=wp[k]
        for j,ids in enumerate(group,1):
            obligations=[]
            for i in ids:
                m=maps[i];q=req[i]
                require(m["Verification_ID"]==q["Verification_ID"] and m["Evidence"]=="NOT RUN" and m["Independent_review"]=="OPEN","trace or acceptance mismatch")
                require(m["Mapping_status"] in ("UNMAPPED","CANDIDATE_PARTIAL"),"mapping status")
                obligations.append({"id":i,"verification_id":q["Verification_ID"],"owner_role":q["Owner"],
                                    "scope":q["Scope"],"allocation_scope":q["Allocation_scope"],"requirement":q["Requirement"],
                                    "acceptance":q["Acceptance"],"mapping_status":m["Mapping_status"],
                                    "candidate_paths":m["Candidate_implementation_paths"].split(";") if m["Candidate_implementation_paths"] else [],
                                    "remaining_gap":m["Scope_and_remaining_gap"],"evidence":"NOT RUN","independent_review":"OPEN"})
            lanes.append({"lane_id":f"{k}-{j:02d}","work_package":k,"domain":p["Domain"],"deliverable":p["Deliverable"],
                          "design_documents":p["Design_documents"].split(";"),"exit_evidence":p["Exit_evidence"],
                          "assignment":"UNASSIGNED","requirements":obligations})
    assigned=[q["id"] for l in lanes for q in l["requirements"]]
    require(len(lanes)==lane_count and len(assigned)==len(set(assigned)) and set(assigned)==set(req),"lane partition")
    return {"schema":1,"inventory_sha256":sha(canonical({"requirements":requirements,"mappings":mappings,"packages":packages})),
            "lane_count":lane_count,"requirement_count":len(req),
            "mapping_counts":dict(Counter(m["Mapping_status"] for m in maps.values())),
            "lanes":lanes,"agents_dispatched":0,"qualification_asserted":False,
            "limitations":"Planning partition only. No agent execution, priority or effort estimate, semantic dependency closure, evidence acceptance or reviewer assignment."}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--lanes",type=int,default=30)
    a=p.parse_args()
    print(json.dumps(plan(read(ROOT/"docs/requirements-v2/Z12.csv"),read(ROOT/"requirements/CURRENT-IMPLEMENTATION.csv"),
                          read(ROOT/"requirements/WORK-PACKAGES.csv"),a.lanes),indent=2,ensure_ascii=False))
if __name__=="__main__":main()
