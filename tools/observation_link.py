# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Bounded in-process synthetic observation contract; no physical bus or actuator operations."""
import re
from lab_recording import require
from ordered_observation import OrderedObservation,MAX

def integer(x,lo,hi):
    return type(x) is int and lo<=x<=hi
def name(x):
    return type(x) is str and re.fullmatch(r"[a-z][a-z0-9_-]{0,31}",x) is not None

class Link:
    def __init__(self,members,deadline_ms):
        require(type(members) is list and 1<=len(members)<=16 and
                all(name(x) for x in members) and len(set(members))==len(members),"members")
        require(integer(deadline_ms,1,60000),"deadline")
        self.members=tuple(sorted(members));self.deadline=deadline_ms
        self.order=OrderedObservation();self.ready=False;self.receipt=None;self.values=None;self.clock=None
    def connect(self,epoch):
        self.order.admit(epoch)
        self.ready=True;self.receipt=None;self.values=None
    def disconnect(self):
        self.ready=False;self.receipt=None;self.values=None
    def receive(self,epoch,sequence,logical_ms,receipt_ms,values):
        require(integer(receipt_ms,0,MAX),"receipt time")
        require(type(values) is dict and set(values)<=set(self.members) and
                all(integer(v,-2**31,2**31-1) for v in values.values()),"member values")
        require(integer(sequence,0,MAX) and integer(logical_ms,0,MAX),"sample bounds")
        if self.clock is not None and receipt_ms<self.clock:return "STALE_RECEIPT_CLOCK"
        self.clock=receipt_ms
        if not self.ready:return "UNAVAILABLE"
        status=self.order.observe(epoch,sequence,logical_ms)
        if status!="OBSERVED":return status
        self.receipt=receipt_ms
        # A partial generation invalidates the previous group rather than filling gaps from it.
        self.values=dict(values) if set(values)==set(self.members) else None
        return "OBSERVED" if self.values is not None else "INCOMPLETE"
    def snapshot(self,now):
        require(integer(now,0,MAX) and (self.clock is None or now>=self.clock),"snapshot clock")
        self.clock=now
        age=None if self.receipt is None else now-self.receipt
        status=("UNAVAILABLE" if not self.ready or age is None else
                "STALE" if age>self.deadline else "INCOMPLETE" if self.values is None else "SIMULATED")
        return {"epoch":self.order.epoch,"status":status,"age_ms":age,
                "generation":self.order.last_seq if status=="SIMULATED" else None,
                "values":dict(self.values) if status=="SIMULATED" else None}

class CyclicSchedule:
    def __init__(self,period_ms,start_ms=0):
        require(integer(period_ms,1,60000) and integer(start_ms,0,MAX),"schedule")
        self.period=period_ms;self.next=start_ms;self.last=None
    def tick(self,now):
        require(integer(now,0,MAX) and (self.last is None or now>=self.last),"clock")
        if now<self.next:
            self.last=now
            return {"due":False,"missed_periods":0,"scheduled_ms":None}
        skipped=(now-self.next)//self.period
        due=self.next+skipped*self.period
        require(due<=MAX-self.period,"schedule exhausted")
        self.last=now
        self.next=due+self.period
        return {"due":True,"missed_periods":skipped,"scheduled_ms":due}

def pack_temperature(temperature_mc,quality):
    """Illustrative 5-byte fixed little-endian fixture, not a standardized bus mapping."""
    require(integer(temperature_mc,-40000,125000) and integer(quality,0,1),"temperature contract")
    return temperature_mc.to_bytes(4,"little",signed=True)+bytes([quality])
def unpack_temperature(raw):
    require(type(raw) is bytes and len(raw)==5,"encoded size")
    value=int.from_bytes(raw[:4],"little",signed=True);quality=raw[4]
    require(pack_temperature(value,quality)==raw,"encoding")
    return {"temperature_mc":value,"quality":quality}
