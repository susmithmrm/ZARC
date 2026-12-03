# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Bounded local observation queues with per-class reserved capacity.

Caller-supplied logical receipt clock. No native scheduler, hardware or control-path access.
"""
from collections import deque
from lab_recording import require
from scoped_evidence import canonical,sha

CLASSES=("log","fault","telemetry","trace")
MAX_TIME=2**53-1
MAX_EVENTS=2**32-1
FIELDS={"generation","fault","temperature_mc","quality","simulated_demand_permille"}

def integer(v,lo,hi):return type(v) is int and lo<=v<=hi

class Retention:
    def __init__(self,profiles):
        require(type(profiles) is dict and set(profiles)==set(CLASSES),"class allocation")
        self.profiles={};self.queues={};self.counters={};self.last={};self.now=0
        for kind in CLASSES:
            p=profiles[kind]
            require(type(p) is dict and set(p)=={"capacity","retention_ms","sample_ms"} and
                    integer(p["capacity"],1,256) and integer(p["retention_ms"],1,60000) and
                    integer(p["sample_ms"],0,p["retention_ms"]),"class profile")
            self.profiles[kind]=dict(p);self.queues[kind]=deque()
            self.counters[kind]={k:0 for k in ("offered","admitted","sampled_out","overload_dropped","expired")}
            self.last[kind]=None
        require(sum(p["capacity"] for p in self.profiles.values())<=512,"total retained record bound")
        self.identity=sha(canonical(self.profiles))
    def advance(self,now):
        require(integer(now,self.now,MAX_TIME),"receipt clock")
        self.now=now
        for kind,q in self.queues.items():
            ttl=self.profiles[kind]["retention_ms"]
            while q and now-q[0][0]>ttl:
                q.popleft();self.counters[kind]["expired"]+=1
    def offer(self,kind,now,record):
        require(kind in CLASSES and type(record) is dict and set(record)==FIELDS,"record schema")
        require(integer(record["generation"],0,MAX_TIME) and integer(record["fault"],0,9) and
                integer(record["temperature_mc"],-40000,125000) and integer(record["quality"],0,1) and
                integer(record["simulated_demand_permille"],0,1000),"record bounds")
        counts=self.counters[kind]
        require(counts["offered"]<MAX_EVENTS,"counter exhausted")
        self.advance(now)
        counts["offered"]+=1
        p=self.profiles[kind];q=self.queues[kind];last=self.last[kind]
        if last is not None and now-last<p["sample_ms"]:
            counts["sampled_out"]+=1;return "SAMPLED_OUT"
        # Separate class queues reserve capacity; a full queue never evicts
        # records from another class. Full class rejects the incoming record.
        if len(q)>=p["capacity"]:
            counts["overload_dropped"]+=1;return "OVERLOAD_DROPPED"
        q.append((now,dict(record)));self.last[kind]=now;counts["admitted"]+=1
        return "RETAINED"
    def snapshot(self,now):
        self.advance(now)
        classes={}
        for kind in CLASSES:
            counts=dict(self.counters[kind]);q=self.queues[kind];retained=len(q)
            require(counts["offered"]==counts["admitted"]+counts["sampled_out"]+counts["overload_dropped"] and
                    counts["admitted"]==retained+counts["expired"],"retention accounting")
            classes[kind]={"profile":dict(self.profiles[kind]),"counts":dict(counts,retained=retained),
                           "records":[{"receipt_ms":t,"record":dict(r)} for t,r in q]}
        return {"schema":1,"profile_sha256":self.identity,"logical_receipt_ms":now,"classes":classes,
                "allocated_record_slots":sum(p["capacity"] for p in self.profiles.values()),
                "retained_record_count":sum(len(q) for q in self.queues.values()),
                "qualification_asserted":False,"limits":"Local bounded logical queues. No measured memory, native concurrency, persistence or critical timing guarantee."}
