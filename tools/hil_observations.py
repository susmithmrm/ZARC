"""Evaluate independently acquired benign indicator bench traces.

This script never commands hardware. It compares externally recorded
admission, observed feedback and disconnect timing against an approved plan.
"""
import argparse
from pathlib import Path
import hashlib
import math
import sys

from evidence_io import dumps, loads, read_bytes

def evaluate(plan, events):
    if not isinstance(plan,dict):
        raise ValueError("bench plan must be an object")
    if not isinstance(events,list) or not events:
        raise ValueError("missing independent trace")
    for key in ("board","firmware_sha256","configuration","instrument","clock","procedure"):
        if not isinstance(plan.get(key),str) or not plan[key].strip():
            raise ValueError("missing bench identity: "+key)
    firmware=plan["firmware_sha256"]
    if len(firmware)!=64 or any(c not in "0123456789abcdef" for c in firmware):
        raise ValueError("invalid firmware SHA-256")
    limit=plan.get("max_feedback_ms")
    if type(limit) not in (float,int) or not math.isfinite(limit) or limit<=0:
        raise ValueError("approved positive feedback deadline required")
    expected=plan.get("expected_value")
    if type(expected) is not int or expected not in (1,2):
        raise ValueError("benign indicator only")
    last=-1
    seen={}
    for event in events:
        if not isinstance(event,dict):
            raise ValueError("trace event must be an object")
        tick=event.get("time_ms")
        if type(tick) not in (int,float) or not math.isfinite(tick) or tick<0 or tick<last:
            raise ValueError("invalid trace clock")
        last=tick
        name=event.get("event")
        if name not in ("admitted","link_disconnected","feedback"):
            raise ValueError("unknown trace event")
        if name in seen:
            raise ValueError("ambiguous observation")
        seen[name]=event
    required={"admitted","link_disconnected","feedback"}
    if set(seen)!=required:
        return {"verdict":"FAIL","reason":"missing required observation",
                "firmware_sha256":firmware,"configuration":plan["configuration"]}
    a,d,f=(seen[k] for k in ("admitted","link_disconnected","feedback"))
    delta=f["time_ms"]-a["time_ms"]
    passed=(a["time_ms"]<=d["time_ms"]<=f["time_ms"] and 0<=delta<limit
            and f.get("source")=="independent_instrument" and type(f.get("value")) is int and f.get("value")==expected
            and f.get("quality")=="VALID")
    return {"verdict":"PASS" if passed else "FAIL","feedback_ms":delta,
            "limit_ms":limit,"configuration":plan["configuration"],
            "firmware_sha256":firmware}

def evaluate_files(plan_path,trace_path):
    plan_snapshot=read_bytes(plan_path)
    trace_snapshot=read_bytes(trace_path)
    result=evaluate(loads(plan_snapshot.decode("utf-8")),
                    loads(trace_snapshot.decode("utf-8")))
    result["plan_sha256"]=hashlib.sha256(plan_snapshot).hexdigest()
    result["trace_sha256"]=hashlib.sha256(trace_snapshot).hexdigest()
    return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--plan",type=Path,required=True)
    p.add_argument("--trace",type=Path,required=True)
    args=p.parse_args()
    try:
        result=evaluate_files(args.plan,args.trace)
    except (OSError,ValueError) as error:
        print("Rejected:",error,file=sys.stderr)
        return 2
    print(dumps(result,indent=2))
    return 0 if result["verdict"]=="PASS" else 1

if __name__=="__main__":
    raise SystemExit(main())
