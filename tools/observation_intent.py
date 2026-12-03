# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Local typed request/feedback fixture for selection of a recorded reference view.

No remote endpoint, hardware command, authentication or actuator authority.
A trusted caller assigns identities and a single observation owner.
"""
from collections import OrderedDict
from copy import deepcopy
from lab_recording import SCENARIOS,require,validate
from reference_lab import verify_oracle
from scoped_evidence import token,canonical,sha,hexid

MAX_TIME=2**53-1
MAX_ID=2**32-1
METHOD="select-recorded-view"

def integer(x,lo,hi):return type(x) is int and lo<=x<=hi

class Intent:
    def __init__(self,sessions,revision,host_digest,retention_ms,capacity):
        require(type(sessions) is dict and 1<=len(sessions)<=4 and all(token(k) and token(v) for k,v in sessions.items()),"declared session inventory")
        require(hexid(revision,40) and hexid(host_digest,64),"expected evidence identity")
        require(integer(retention_ms,1,60000) and integer(capacity,1,16),"retention allocation")
        self.sessions=dict(sessions);self.high={s:0 for s in sessions};self.revision=revision;self.binary=host_digest
        self.retention=retention_ms;self.capacity=capacity;self.now=0
        self.pending=None;self.outcomes=OrderedDict();self.observed=None
    def _time(self,now):
        require(integer(now,self.now,MAX_TIME),"monotonic caller clock")
    def _finish(self,status,now):
        p=self.pending
        self.outcomes[p["key"]]={"fingerprint":p["fingerprint"],"status":status,"finished_ms":now,
                                 "cancellation_requested":p["cancel"]}
        self.pending=None
        while len(self.outcomes)>self.capacity:self.outcomes.popitem(last=False)
    def advance(self,now):
        self._time(now);self.now=now
        if self.pending is not None and now>self.pending["deadline"]:
            self._finish("OUTCOME_UNKNOWN",now)
        while self.outcomes:
            k,v=next(iter(self.outcomes.items()))
            if now-v["finished_ms"]<=self.retention:break
            del self.outcomes[k]
    def _key(self,session,principal,request_id):
        require(type(session) is str and type(principal) is str and session in self.sessions and self.sessions[session]==principal,"declared session identity")
        require(integer(request_id,1,MAX_ID),"request identity")
        return (session,principal,METHOD,request_id)
    def submit(self,request,now):
        self._time(now)
        require(type(request) is dict and set(request)=={"session","principal","method","request_id","major","scenario","valid_from_ms","valid_until_ms"},"request schema")
        key=self._key(request["session"],request["principal"],request["request_id"])
        if request["method"]!=METHOD:return "UNSUPPORTED_OPERATION"
        if not integer(request["major"],1,65535) or request["major"]!=1:return "INCOMPATIBLE_VERSION"
        if request["scenario"] not in SCENARIOS:return "INVALID_VALUE"
        require(integer(request["valid_from_ms"],0,MAX_TIME) and integer(request["valid_until_ms"],request["valid_from_ms"],MAX_TIME) and request["valid_until_ms"]-request["valid_from_ms"]<=60000,"request validity allocation")
        fingerprint=sha(canonical(request))
        self.advance(now)
        if self.pending is not None and self.pending["key"]==key:
            if self.pending["fingerprint"]!=fingerprint:return "IDENTITY_CONFLICT"
            return "CANCELLATION_REQUESTED" if self.pending["cancel"] else "ACKNOWLEDGED"
        if key in self.outcomes:
            old=self.outcomes[key]
            return old["status"] if old["fingerprint"]==fingerprint else "IDENTITY_CONFLICT"
        if request["request_id"]<=self.high[key[0]]:return "OUTCOME_UNKNOWN"
        if not request["valid_from_ms"]<=now<=request["valid_until_ms"]:return "OUTSIDE_VALIDITY_WINDOW"
        if self.pending is not None:return "BUSY"
        self.high[key[0]]=request["request_id"]
        self.pending={"key":key,"fingerprint":fingerprint,"scenario":request["scenario"],
                      "deadline":request["valid_until_ms"],"cancel":False}
        return "ACKNOWLEDGED"
    def cancel(self,session,principal,request_id,now):
        key=self._key(session,principal,request_id);self.advance(now)
        if self.pending is not None and self.pending["key"]==key:
            self.pending["cancel"]=True;return "CANCELLATION_REQUESTED"
        if key in self.outcomes:return self.outcomes[key]["status"]
        return "OUTCOME_UNKNOWN"
    def feedback(self,session,principal,request_id,record,now):
        # Trusted local owner submits evidence separately from request admission.
        key=self._key(session,principal,request_id);self._time(now)
        validate(record);verify_oracle(record["frames"],record["scenario"])
        require(record["source_commit"]==self.revision and record["binary_sha256"]==self.binary,"feedback source identity")
        self.advance(now)
        if self.pending is None or self.pending["key"]!=key:return "NO_PENDING_CONFIRMATION"
        if self.pending["scenario"]!=record["scenario"]:return "INCOMPATIBLE_FEEDBACK"
        self.observed={"scenario":record["scenario"],"record_sha256":sha(canonical(record)),
                       "request_id":request_id,"session":session,"confirmed_ms":now}
        self._finish("CONFIRMED_RECORDED_VIEW",now)
        return "CONFIRMED_RECORDED_VIEW"
    def snapshot(self,now):
        self.advance(now)
        return {"schema":1,"observed_view":deepcopy(self.observed),
                "pending":None if self.pending is None else {"session":self.pending["key"][0],
                   "request_id":self.pending["key"][3],"scenario":self.pending["scenario"],"cancellation_requested":self.pending["cancel"]},
                "retained_outcomes":len(self.outcomes),"retention_capacity":self.capacity,
                "qualification_asserted":False,"limits":"Trusted local declared identities; historical recording selection only; no physical state or remote authorization."}
