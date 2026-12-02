# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Trusted local evidence exchange and separate recipient decision records.

Integrity is relative to an independently supplied expected manifest digest.
No signature verification, remote authorization, or assurance approval.
"""
import hashlib
import json
from pathlib import Path
import re
from lab_recording import require,loads
MAX_FILE=8*1024*1024

def canonical(x):
    return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")
def sha(x):return hashlib.sha256(x).hexdigest()
def token(x):return type(x) is str and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,79}",x) is not None
def hexid(x,n):return type(x) is str and re.fullmatch("[a-f0-9]{"+str(n)+"}",x) is not None

def manifest(owner,revision,scope,method,assumptions,entries):
    require(token(owner) and hexid(revision,40) and token(scope) and token(method),"scope identity")
    require(type(assumptions) is list and 0<len(assumptions)<=16 and
            all(type(a) is str and 0<len(a)<=300 for a in assumptions),"assumptions")
    require(type(entries) is list and 0<len(entries)<=32,"entry count")
    names=set()
    for e in entries:
        require(type(e) is dict and set(e)=={"name","status","bytes","sha256"} and token(e["name"]) and
                e["name"] not in names,"entry identity")
        names.add(e["name"])
        if e["status"]=="AVAILABLE":
            require(type(e["bytes"]) is int and 0<=e["bytes"]<=MAX_FILE and hexid(e["sha256"],64),"available identity")
        else:require(e["status"]=="WITHHELD" and e["bytes"] is None and e["sha256"] is None,"withheld semantics")
    return {"schema":1,"owner":owner,"revision":revision,"scope":scope,"method":method,
            "assumptions":assumptions,"entries":entries,"source_decision":"none"}

def verify(raw,expected_sha,directory,scope):
    require(type(raw) is bytes and 0<len(raw)<=65536 and hexid(expected_sha,64) and sha(raw)==expected_sha,
            "manifest digest")
    m=loads(raw.decode("utf-8"))
    require(type(m) is dict and set(m)=={"schema","owner","revision","scope","method","assumptions","entries","source_decision"},"manifest fields")
    require(type(m["schema"]) is int and m["schema"]==1,"manifest schema")
    require(m==manifest(m["owner"],m["revision"],m["scope"],m["method"],m["assumptions"],m["entries"])
            and m["scope"]==scope,"unsupported scope")
    root=Path(directory).resolve();results=[]
    for e in m["entries"]:
        path=root/e["name"]
        if e["status"]=="WITHHELD":
            require(not path.exists() and not path.is_symlink(),"unexpected withheld payload")
            results.append({"name":e["name"],"status":"UNAVAILABLE"});continue
        require(path.is_file() and not path.is_symlink() and path.resolve().parent==root,"payload path")
        with path.open("rb") as f:data=f.read(MAX_FILE+1)
        require(len(data)==e["bytes"] and sha(data)==e["sha256"],"payload integrity")
        results.append({"name":e["name"],"status":"INTEGRITY_MATCH"})
    return {"schema":1,"manifest_sha256":expected_sha,"owner":m["owner"],"revision":m["revision"],
            "scope":scope,"entries":results,"origin_authenticated":False,"qualification_asserted":False}

def recipient_record(report,recipient,decision,reason,authority_ref):
    require(token(recipient) and token(authority_ref) and decision in ("ACCEPT","REJECT","DEFER")
            and type(reason) is str and 0<len(reason)<=1000,"recipient declaration")
    fields={"schema","manifest_sha256","owner","revision","scope","entries","origin_authenticated","qualification_asserted"}
    require(type(report) is dict and set(report)==fields and type(report["schema"]) is int and report["schema"]==1
            and report["qualification_asserted"] is False and report["origin_authenticated"] is False
            and hexid(report["manifest_sha256"],64) and hexid(report["revision"],40)
            and token(report["owner"]) and token(report["scope"]),"report identity")
    require(type(report["entries"]) is list and 0<len(report["entries"])<=32,"report entry inventory")
    seen=set()
    for entry in report["entries"]:
        require(type(entry) is dict and set(entry)=={"name","status"} and token(entry["name"])
                and entry["name"] not in seen and entry["status"] in ("INTEGRITY_MATCH","UNAVAILABLE"),"report entry")
        seen.add(entry["name"])
    if decision=="ACCEPT":
        require(all(e["status"]=="INTEGRITY_MATCH" for e in report["entries"]),"unavailable material blocks scoped accept declaration")
    return {"schema":1,"recipient":recipient,"declared_authority_ref":authority_ref,
            "declared_decision":decision,"reason":reason,"scope":report["scope"],
            "manifest_sha256":report["manifest_sha256"],"verification_report_sha256":sha(canonical(report)),
            "authority_verified":False,"qualification_asserted":False,
            "source_decision_changed":False}
