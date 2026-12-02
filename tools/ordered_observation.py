# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Ordered observation receiver contract; explicit local epoch admission, no actuator route."""
import re
from lab_recording import require

MAX=2**64-1
class OrderedObservation:
    def __init__(self):
        self.epoch=None;self.retired=set();self.last_seq=None;self.last_time=None
    def admit(self,epoch):
        require(type(epoch) is str and re.fullmatch(r"[a-f0-9]{32}",epoch) is not None,"epoch identity")
        require(epoch!=self.epoch and epoch not in self.retired and len(self.retired)<64,"epoch reuse or capacity")
        if self.epoch is not None:self.retired.add(self.epoch)
        self.epoch=epoch;self.last_seq=None;self.last_time=None
    def observe(self,epoch,sequence,logical_ms):
        require(type(sequence) is int and 0<=sequence<=MAX and type(logical_ms) is int and 0<=logical_ms<=MAX,"sample bounds")
        if self.epoch is None or epoch!=self.epoch:return "UNADMITTED_EPOCH"
        if self.last_seq is not None:
            if sequence==self.last_seq:return "DUPLICATE"
            if sequence<self.last_seq:return "STALE_SEQUENCE"
            if logical_ms<self.last_time:return "STALE_TIME"
        self.last_seq=sequence;self.last_time=logical_ms
        return "OBSERVED"
