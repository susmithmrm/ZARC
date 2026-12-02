"""Observation-only reconciliation of recorded reference execution.

Offline receipt age is provided by the caller in one declared clock domain.
No claim of synchronized ECU clocks, physical feedback or live vehicle control.
"""
import argparse
import json
from pathlib import Path
import re
from lab_recording import load, loads, require, validate, MAX_BYTES

def hex_id(value,length):
    return isinstance(value,str) and re.fullmatch("[0-9a-f]{"+str(length)+"}",value) is not None

def reconcile(topology, reports, now_ms):
    require(type(topology) is dict and set(topology)=={"schema","nodes","receipt_clock"} and
            type(topology["schema"]) is int and topology["schema"]==1 and
            topology["receipt_clock"]=="caller-logical-ms","topology schema")
    require(type(now_ms) is int and 0<=now_ms<=2**53-1,"receipt time")
    require(type(topology["nodes"]) is list and 0<len(topology["nodes"])<=64,"node count")
    expected={}
    for n in topology["nodes"]:
        require(type(n) is dict and set(n)=={"id","provider","source_commit","binary_sha256","max_receipt_age_ms"},
                "node fields")
        require(type(n["id"]) is str and re.fullmatch("[a-z][a-z0-9_-]{0,63}",n["id"]) and n["id"] not in expected,
                "node identity")
        require(n["provider"] in ("native-host-c-reference","zephyr-native-sim") and
                hex_id(n["source_commit"],40) and hex_id(n["binary_sha256"],64),"expected build identity")
        require(type(n["max_receipt_age_ms"]) is int and 0<=n["max_receipt_age_ms"]<=86400000,"receipt age limit")
        expected[n["id"]]=n
    require(type(reports) is list and len(reports)<=64,"report count")
    observed={}
    for r in reports:
        require(type(r) is dict and set(r)=={"node_id","received_ms","record"},"report fields")
        require(type(r["node_id"]) is str and re.fullmatch("[a-z][a-z0-9_-]{0,63}",r["node_id"]) and
                r["node_id"] not in observed,"duplicate or invalid report identity")
        require(type(r["received_ms"]) is int and 0<=r["received_ms"]<=now_ms,"receipt time invalid")
        validate(r["record"])
        observed[r["node_id"]]=r
    results=[]
    for node in sorted(set(expected)|set(observed)):
        e,r=expected.get(node),observed.get(node)
        age=None if r is None else now_ms-r["received_ms"]
        value=None
        if e is None:
            status="UNEXPECTED"
        elif r is None:
            status="UNAVAILABLE"
        elif any(r["record"][k]!=e[k] for k in ("provider","source_commit","binary_sha256")):
            status="IDENTITY_MISMATCH"
        elif age>e["max_receipt_age_ms"]:
            status="STALE_RECEIPT"
        else:
            status="SIMULATED"
            f=r["record"]["frames"][-1]
            value={"generation":f["generation"],"logical_ms":f["now_ms"],
                   "simulated_demand_permille":f["simulated_demand_permille"],"fault":f["fault"],
                   "raw_input_quality":f["input_quality"]}
        results.append({"node_id":node,"status":status,"receipt_age_ms":age,"observation":value,
                        "expected":e,"observed_identity":None if r is None else
                        {k:r["record"][k] for k in ("provider","source_commit","binary_sha256","controller")}})
    return {"schema":1,"receipt_clock":topology["receipt_clock"],"now_ms":now_ms,
            "nodes":results,"qualification_asserted":False,"admission":"none",
            "limitations":"Caller logical receipt clock only; recorded reference observations, not live topology or physical feedback."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("topology",type=Path)
    p.add_argument("--now-ms",required=True,type=int)
    p.add_argument("--report",nargs=3,action="append",default=[],metavar=("NODE","RECEIPT_MS","RECORD"))
    args=p.parse_args()
    with args.topology.open("rb") as f:
        raw=f.read(MAX_BYTES+1)
    require(0<len(raw)<=MAX_BYTES,"topology size")
    records=[{"node_id":n,"received_ms":int(t),"record":load(Path(path))}
             for n,t,path in args.report]
    print(json.dumps(reconcile(loads(raw.decode("utf-8")),records,args.now_ms),indent=2))

if __name__=="__main__":
    main()
