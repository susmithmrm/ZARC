# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Logical-time coordination contract, not a simulator or physical clock."""
from lab_recording import require
import re
class Coordinator:
    def __init__(self,participants,step_ms,epoch):
        require(type(participants) is list and 1<=len(participants)<=16 and all(type(p) is str and re.fullmatch("[a-z][a-z0-9_-]{0,31}",p) for p in participants) and len(set(participants))==len(participants),"participants")
        require(type(step_ms) is int and 1<=step_ms<=1000,"step")
        self.participants=tuple(participants);self.step_ms=step_ms;self.retired=set()
        self.epoch=None;self.reset(epoch)
    def reset(self,epoch):
        require(type(epoch) is str and re.fullmatch("[a-f0-9]{32}",epoch) and epoch!=self.epoch and epoch not in self.retired and len(self.retired)<64,"epoch")
        if self.epoch is not None:self.retired.add(self.epoch)
        self.epoch=epoch;self.now=0;self.received=set()
    def report(self,participant,epoch,t,status):
        require(participant in self.participants and epoch==self.epoch and type(t) is int and t==self.now and participant not in self.received,"step identity")
        require(status in ("READY","UNAVAILABLE"),"participant status")
        if status=="READY":self.received.add(participant)
        return self.snapshot()
    def snapshot(self):
        return {"epoch":self.epoch,"logical_ms":self.now,"missing":sorted(set(self.participants)-self.received),
                "ready":len(self.received)==len(self.participants),"qualification_asserted":False}
    def advance(self):
        require(self.snapshot()["ready"] and self.now+self.step_ms<=86400000,"missing participant or time bound")
        self.now+=self.step_ms;self.received.clear();return self.snapshot()
