# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Local synthetic event policy over validated observations, not a UDS/DEM implementation."""
from copy import deepcopy
from lab_recording import require,validate
from reference_lab import verify_oracle
from scoped_evidence import token,canonical,sha

def integer(v,lo,hi):return type(v) is int and lo<=v<=hi

class EventPolicy:
    def __init__(self,descriptors,functions):
        require(type(descriptors) is list and 1<=len(descriptors)<=16,"event descriptors")
        self.events={};codes=set()
        for d in deepcopy(descriptors):
            require(type(d) is dict and set(d)=={"id","fault_code","diagnostic_code","debounce","aging","max_occurrences","max_age_ms"},"descriptor fields")
            require(token(d["id"]) and token(d["diagnostic_code"]) and d["id"] not in self.events and d["diagnostic_code"] not in codes,"event identity")
            require(integer(d["fault_code"],1,9) and integer(d["debounce"],1,100) and integer(d["aging"],1,100) and
                    integer(d["max_occurrences"],1,65535) and integer(d["max_age_ms"],1,60000),"event bounds")
            self.events[d["id"]]={"descriptor":d,"bad":0,"good":0,"active":False,"count":0,"freeze":None,
                                   "last":None,"measured_fault":None,"qualification":"UNKNOWN","storage_enabled":False}
            codes.add(d["diagnostic_code"])
        require(type(functions) is dict and 1<=len(functions)<=16 and all(token(k) for k in functions),"function identity")
        require(all(type(v) is list and len(v)==len(set(v)) and set(v)<=set(self.events) for v in functions.values()),"function allocation")
        self.functions=deepcopy(functions);self.identity=sha(canonical({"events":descriptors,"functions":functions}));self.now=None
    def observe(self,frame,enable,storage):
        require(type(frame) is dict and set(frame)=={"logical_ms","fault","temperature_mc","quality"} and
                integer(frame["logical_ms"],0,86400000) and integer(frame["fault"],0,9) and
                integer(frame["temperature_mc"],-2**31,2**31-1) and integer(frame["quality"],0,1),"observation fields")
        now=frame["logical_ms"]
        require(self.now is None or now>self.now,"ordered logical observation")
        require(type(enable) is dict and type(storage) is dict and set(enable)==set(storage)==set(self.events) and
                all(type(v) is bool for v in list(enable.values())+list(storage.values())),"event policy flags")
        self.now=now
        for key,e in self.events.items():
            d=e["descriptor"];e["last"]=now;e["measured_fault"]=frame["fault"];e["storage_enabled"]=storage[key]
            if not enable[key] or frame["quality"]==0:
                e["bad"]=e["good"]=0;e["qualification"]="UNAVAILABLE"
                continue
            if frame["fault"]==d["fault_code"]:
                e["bad"]=min(d["debounce"],e["bad"]+1);e["good"]=0
                if e["bad"]>=d["debounce"]:
                    if not e["active"]:
                        if storage[key]:
                            e["count"]=min(d["max_occurrences"],e["count"]+1);e["freeze"]=dict(frame)
                    e["active"]=True
            else:
                e["bad"]=0;e["good"]=min(d["aging"],e["good"]+1)
                if e["good"]>=d["aging"]:e["active"]=False
            e["qualification"]="ACTIVE" if e["active"] else "PENDING" if e["bad"] else "INACTIVE"
    def snapshot(self,now):
        require(integer(now,0,86400000) and (self.now is None or now>=self.now),"snapshot time")
        result={}
        for k,e in sorted(self.events.items()):
            status=e["qualification"]
            if e["last"] is None or now-e["last"]>e["descriptor"]["max_age_ms"]:status="UNAVAILABLE"
            result[k]={"diagnostic_code":e["descriptor"]["diagnostic_code"],"status":status,
                       "last_measured_fault":e["measured_fault"],"occurrences":e["count"],
                       "freeze_frame":deepcopy(e["freeze"]),"storage_enabled":e["storage_enabled"]}
        availability={}
        for k,events in sorted(self.functions.items()):
            states=[result[e]["status"] for e in events]
            availability[k]="INHIBITED" if "ACTIVE" in states else "UNAVAILABLE" if any(s!="INACTIVE" for s in states) else "SIMULATED_AVAILABLE"
        return {"schema":1,"policy_sha256":self.identity,"logical_ms":now,"events":result,
                "function_availability":availability,"persistence":"UNAVAILABLE","qualification_asserted":False,
                "limits":"Synthetic local event policy; no diagnostic protocol, physical function inhibition or persistence."}

def from_record(record,policy,enable,storage):
    validate(record);verify_oracle(record["frames"],record["scenario"])
    for f in record["frames"]:
        policy.observe({"logical_ms":f["now_ms"],"fault":f["fault"],"temperature_mc":f["temperature_mc"],"quality":f["input_quality"]},enable,storage)
    return {"source_commit":record["source_commit"],"binary_sha256":record["binary_sha256"],"scenario":record["scenario"],
            "observation":policy.snapshot(record["frames"][-1]["now_ms"])}
