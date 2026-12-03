# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Read a frozen work-packet allocation and emit exact canonical worker instructions.

No agent execution, branch mutation, or acceptance decisions.
"""
import argparse
import csv
import io
import json
from pathlib import Path
import subprocess
from collections import Counter
from lab_recording import require,loads
from scoped_evidence import hexid
from workstream_inventory import unique,ROOT

MANIFEST=ROOT/"requirements/UNMAPPED-30-PACKETS.json"
PATHS=("requirements/CURRENT-IMPLEMENTATION.csv","docs/requirements-v2/Z12.csv","requirements/WORK-PACKAGES.csv")

def baseline_rows(revision,path):
    require(hexid(revision,40) and path in PATHS,"baseline identity")
    text=subprocess.check_output(["git","show",revision+":"+path],cwd=ROOT,text=True,timeout=10)
    return list(csv.DictReader(io.StringIO(text)))

def validate_packets(manifest,mapping,requirements,packages):
    require(type(manifest) is dict and manifest["schema"]==1 and hexid(manifest["baseline_commit"],40),"manifest identity")
    require((manifest["source_ledger"],manifest["canonical_requirements"],manifest["work_packages"])==PATHS,"source paths")
    require(manifest["agents_dispatched"]==0 and manifest["acceptance"]=="NOT RUN" and manifest["independent_review"]=="OPEN","not a dispatch or acceptance record")
    maps=unique(mapping,"Requirement_ID");req=unique(requirements,"ID");wp=unique(packages,"ID")
    require(set(maps)==set(req),"canonical coverage")
    pending={k for k,m in maps.items() if m["Mapping_status"]=="UNMAPPED"}
    lanes=manifest["lanes"]
    require(type(lanes) is list and len(lanes)==manifest["lane_count"]==30 and len(pending)==manifest["count"]==207,"snapshot count")
    ids=[]
    for i,lane in enumerate(lanes,1):
        require(lane["lane"]==f"AGENT-{i:02d}" and lane["assignment"]=="UNASSIGNED","lane identity or assignment")
        package=wp[lane["work_package"]]
        require(lane["domain"]==package["Domain"],"domain mismatch")
        items=lane["requirement_ids"]
        require(type(items) is list and bool(items),"empty packet")
        for key in items:
            require(key in pending and maps[key]["Work_package"]==lane["work_package"] and
                    key in package["Requirement_IDs"].split(";"),"requirement allocation")
            require(maps[key]["Evidence"]=="NOT RUN" and maps[key]["Independent_review"]=="OPEN" and
                    maps[key]["Verification_ID"]==req[key]["Verification_ID"],"acceptance trace")
        ids.extend(items)
    require(len(ids)==len(set(ids)) and set(ids)==pending,"duplicate or missing requirement")
    return maps,req,wp

def packet(manifest,mapping,requirements,packages,lane_id):
    maps,req,wp=validate_packets(manifest,mapping,requirements,packages)
    selected=[l for l in manifest["lanes"] if l["lane"]==lane_id]
    require(len(selected)==1,"unknown lane")
    lane=selected[0];p=wp[lane["work_package"]]
    return {"baseline_commit":manifest["baseline_commit"],"assignment":"UNASSIGNED","lane":lane_id,
            "work_package":lane["work_package"],"domain":lane["domain"],"deliverable":p["Deliverable"],
            "design_documents":p["Design_documents"].split(";"),"exit_evidence":p["Exit_evidence"],
            "requirements":[{"canonical":req[k],"baseline_mapping":maps[k]} for k in lane["requirement_ids"]],
            "worker_instructions":["Re-read current main and compare this baseline; do not duplicate merged work.",
                "Use a separate branch, trace every changed requirement to executable or externally owned evidence.",
                "Prefer maintained upstream providers and existing domain source; do not duplicate an operating system or standard.",
                "Run appropriate positive, negative, integration and regression tests; preserve exact source and provider identities.",
                "Record actual scope, unresolved gaps and required independent review; never mark partial coverage accepted.",
                "Submit a PR with evidence; merge only after required checks and conflict resolution."],
            "qualification_asserted":False,"agents_dispatched":0}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--lane");a=p.parse_args()
    m=loads(MANIFEST.read_text(encoding="utf-8"))
    rows=[baseline_rows(m["baseline_commit"],path) for path in PATHS]
    validate_packets(m,*rows)
    if a.lane:result=packet(m,*rows,a.lane)
    else:result={"baseline_commit":m["baseline_commit"],"unmapped_count":m["count"],"lane_count":m["lane_count"],
                 "lanes":[{"lane":l["lane"],"domain":l["domain"],"count":len(l["requirement_ids"])} for l in m["lanes"]],
                 "domains":dict(Counter(l["domain"] for l in m["lanes"])),"agents_dispatched":0,
                 "qualification_asserted":False}
    print(json.dumps(result,indent=2,ensure_ascii=False))
if __name__=="__main__":main()
