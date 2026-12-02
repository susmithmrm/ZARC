# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Local deterministic lifecycle fixture; no real hardware or service activation."""
from copy import deepcopy
from graphlib import TopologicalSorter,CycleError
from lab_recording import require
from scoped_evidence import token,canonical,sha

def catalog(descriptors):
    require(type(descriptors) is list and 1<=len(descriptors)<=32,"service inventory")
    items={}
    for d in descriptors:
        require(type(d) is dict and set(d)=={"id","version","dependencies","mandatory","memory_bytes","access","deadline_ms"},"descriptor fields")
        require(token(d["id"]) and token(d["version"]) and d["id"] not in items,"descriptor identity")
        require(type(d["mandatory"]) is bool and type(d["memory_bytes"]) is int and 0<=d["memory_bytes"]<=2**31-1 and
                type(d["deadline_ms"]) is int and 1<=d["deadline_ms"]<=60000 and d["access"]=="OBSERVATION_ONLY","descriptor scope")
        require(type(d["dependencies"]) is list and all(token(x) for x in d["dependencies"]) and
                len(set(d["dependencies"]))==len(d["dependencies"]),"dependencies")
        items[d["id"]]=d
    require(all(set(d["dependencies"])<=set(items) for d in items.values()),"unknown dependency")
    try:order=tuple(TopologicalSorter({k:sorted(items[k]["dependencies"]) for k in sorted(items)}).static_order())
    except CycleError as e:raise ValueError("service dependency cycle") from e
    return items,order

class Lifecycle:
    def __init__(self,descriptors,epoch,memory_budget):
        descriptors=deepcopy(descriptors)
        self.items,self.order=catalog(descriptors)
        require(type(memory_budget) is int and 0<=memory_budget<=2**63-1 and
                sum(d["memory_bytes"] for d in self.items.values())<=memory_budget,"declared memory budget")
        self.identity=sha(canonical(descriptors));self.epochs=set();self.now=0
        self.reset(epoch,"COLD_START",False,0)
    def clock(self,now):
        require(type(now) is int and self.now<=now<=2**53-1,"monotonic caller clock")
        self.now=now
    def reset(self,epoch,cause,retained_valid,now):
        require(token(epoch) and epoch not in self.epochs and len(self.epochs)<64 and
                cause in ("COLD_START","DECLARED_RESET","UNKNOWN") and type(retained_valid) is bool,"reset identity")
        self.clock(now);self.epochs.add(epoch);self.epoch=epoch
        self.reset_cause=cause;self.retained_declared_valid=retained_valid;self.retained_disposition="NOT_REUSED"
        self.state="STOPPED";self.initialized=[];self.pending=None;self.released=[]
        self.configuration_valid=False;self.hardware_ready=False
    def startup(self,configuration_valid,hardware_ready,now):
        require(self.state=="STOPPED" and type(configuration_valid) is bool and type(hardware_ready) is bool,"startup precondition")
        self.clock(now);self.configuration_valid=configuration_valid;self.hardware_ready=hardware_ready
        if not configuration_valid or not hardware_ready:self.state="UNAVAILABLE";return
        self.state="STARTING";self.next_service()
    def next_service(self):
        if len(self.initialized)==len(self.order):
            self.state="READY";self.pending=None;return
        k=self.order[len(self.initialized)]
        self.pending=(k,self.now+self.items[k]["deadline_ms"])
    def rollback(self):
        self.released.extend(reversed(self.initialized));self.initialized.clear()
        self.pending=None;self.state="UNAVAILABLE"
    def initialization(self,epoch,service,status,now):
        require(epoch==self.epoch and self.state=="STARTING" and self.pending is not None and
                service==self.pending[0] and status in ("OK","FAILED","PENDING"),"initialization identity")
        self.clock(now)
        if now>self.pending[1] or status=="FAILED":self.rollback()
        elif status=="OK":self.initialized.append(service);self.next_service()
    def tick(self,now):
        self.clock(now)
        if self.state=="STARTING" and now>self.pending[1]:self.rollback()
    def quiesce(self,now):
        require(self.state=="READY","quiesce precondition");self.clock(now);self.state="QUIESCENT"
    def suspend(self,now):
        require(self.state=="QUIESCENT","suspend precondition");self.clock(now);self.state="SUSPENDED"
    def resume(self,dependencies_ok,feedback_ok,now):
        require(self.state=="SUSPENDED" and type(dependencies_ok) is bool and type(feedback_ok) is bool,"resume precondition")
        self.clock(now)
        if dependencies_ok and feedback_ok:self.state="READY"
        else:self.rollback()
    def stop(self,now):
        require(self.state in ("READY","QUIESCENT","SUSPENDED","UNAVAILABLE","STARTING"),"stop precondition")
        self.clock(now);self.rollback();self.state="STOPPED"
    def observation(self,epoch,service):
        require(service in self.items,"unknown service")
        return {"status":"SIMULATED_AVAILABLE" if epoch==self.epoch and self.state=="READY" and service in self.initialized else "UNAVAILABLE",
                "epoch":self.epoch,"service":service,"qualification_asserted":False}
    def snapshot(self):
        return {"schema":1,"catalog_sha256":self.identity,"state":self.state,"epoch":self.epoch,
                "reset_cause":self.reset_cause,"retained_declared_valid":self.retained_declared_valid,"retained_state":self.retained_disposition,
                "initialized":list(self.initialized),"released":list(self.released),
                "pending":None if self.pending is None else list(self.pending),"qualification_asserted":False}
