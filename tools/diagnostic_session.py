# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Scoped local read-only diagnostic session over a validated reference recording.

Trusted caller-declared client identities; no external endpoint, authentication,
vehicle diagnostic protocol, hardware operations or physical authority.
"""
from copy import deepcopy
from lab_recording import require,validate
from reference_lab import verify_oracle
from diagnostic_observation import EventPolicy,from_record
from scoped_evidence import token,canonical,sha

MAX_MS=86400000
OPERATIONS=("read-events","read-availability")
CATALOG_SCHEMA=1

def integer(value,lo,hi):return type(value) is int and lo<=value<=hi

class DiagnosticSession:
    def __init__(self,clients,record,descriptors,functions,capacity,ttl_ms):
        require(type(clients) is dict and 1<=len(clients)<=8 and
                all(token(k) and type(v) is list and len(v)<=len(OPERATIONS) and
                    all(op in OPERATIONS for op in v) and len(v)==len(set(v))
                    for k,v in clients.items()),"declared client profile")
        require(integer(capacity,1,len(clients)) and integer(ttl_ms,1,60000),"session limits")
        validate(record);verify_oracle(record["frames"],record["scenario"])
        policy=EventPolicy(descriptors,functions)
        flags={k:True for k in policy.events}
        self.evidence=from_record(record,policy,flags,flags)
        self.evidence["record_sha256"]=sha(canonical(record))
        self.clients={k:tuple(v) for k,v in clients.items()}
        self.catalog={
            "read-events":{
                "response":"RECORDED_DIAGNOSTIC_OBSERVATION",
                "diagnostic_codes":{k:v["descriptor"]["diagnostic_code"]
                                    for k,v in sorted(policy.events.items())},
            },
            "read-availability":{
                "response":"RECORDED_DIAGNOSTIC_OBSERVATION",
                "function_ids":sorted(policy.functions),
            },
        }
        self.capacity=capacity;self.ttl=ttl_ms;self.sessions={};self.now=0
        self.next_id=1;self.ready=False
    def advance(self,now):
        require(integer(now,self.now,MAX_MS),"caller monotonic time")
        self.now=now
        for client,session in list(self.sessions.items()):
            if now>session["expires_ms"]:del self.sessions[client]
    def availability(self,ready,now):
        require(type(ready) is bool,"owner state")
        self.advance(now);self.ready=ready
        if not ready:self.sessions.clear()
    def open(self,client,now):
        require(token(client),"client identity")
        self.advance(now)
        if not self.ready:return {"status":"UNAVAILABLE"}
        if client not in self.clients or not self.clients[client]:return {"status":"REFUSED"}
        if client in self.sessions:return {"status":"ALREADY_OPEN"}
        if len(self.sessions)>=self.capacity:return {"status":"BUSY"}
        require(self.next_id<=2**32-1 and now<=MAX_MS-self.ttl,"session identity or deadline exhausted")
        session={"id":self.next_id,"expires_ms":now+self.ttl}
        self.next_id+=1;self.sessions[client]=session
        return {"status":"OPEN","session":session["id"],"expires_ms":session["expires_ms"]}
    def _active_status(self,client,session,now):
        self.advance(now)
        if not self.ready:return "UNAVAILABLE"
        current=self.sessions.get(client)
        if current is None or current["id"]!=session:return "NO_ACTIVE_SESSION"
        return None
    def describe(self,client,session,version,now):
        require(token(client) and integer(session,1,2**32-1) and integer(version,1,65535),
                "catalog request fields")
        status=self._active_status(client,session,now)
        if status is not None:return {"status":status,"data":None}
        if version!=CATALOG_SCHEMA:return {"status":"UNSUPPORTED_VERSION","data":None}
        catalog={"schema":CATALOG_SCHEMA,
                 "operations":{op:self.catalog[op] for op in self.clients[client]},
                 "read_only":True,"current_measurement":False}
        return {"status":"RECORDED_DIAGNOSTIC_CATALOG","data":deepcopy(catalog),
                "catalog_sha256":sha(canonical(catalog))}
    def request(self,client,session,operation,now):
        require(token(client) and integer(session,1,2**32-1) and token(operation),"request fields")
        status=self._active_status(client,session,now)
        if status is not None:return {"status":status,"data":None}
        if operation not in self.clients[client]:return {"status":"REFUSED","data":None}
        snapshot=self.evidence["observation"]
        value=snapshot["events"] if operation=="read-events" else snapshot["function_availability"]
        return {"status":"RECORDED_DIAGNOSTIC_OBSERVATION","data":deepcopy(value),
                "source_commit":self.evidence["source_commit"],"binary_sha256":self.evidence["binary_sha256"],
                "record_sha256":self.evidence["record_sha256"],"scenario":self.evidence["scenario"],
                "recorded_logical_ms":snapshot["logical_ms"],"current_measurement":False,
                "qualification_asserted":False}
    def close(self,client,session,now):
        require(token(client) and integer(session,1,2**32-1),"session identity")
        self.advance(now)
        if client not in self.sessions or self.sessions[client]["id"]!=session:return "NO_ACTIVE_SESSION"
        del self.sessions[client];return "CLOSED"
