# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Local read-only observation broker with a finite shared admission pool."""
from collections import Counter
import socket

REQUEST = b"SNAP"
MAX_PEERS = 8


class Broker:
    def __init__(self, peers, core, *, capacity=4, reserve=1, quota=2):
        if (type(peers) is not dict or not 1 <= len(peers) <= MAX_PEERS or
                not all(isinstance(s, socket.socket) and s.family == socket.AF_UNIX
                        and s.type == socket.SOCK_DGRAM and s.fileno() >= 0
                        for s in peers.values()) or core not in peers):
            raise ValueError("invalid private datagram peers")
        if len({s.fileno() for s in peers.values()}) != len(peers):
            raise ValueError("peer descriptors must be distinct")
        if (not all(type(n) is int for n in (capacity, reserve, quota)) or
                not 1 <= reserve < capacity <= 32 or not 1 <= quota <= capacity):
            raise ValueError("invalid slot allocation")
        self.peers = dict(peers)
        self.core, self.capacity, self.reserve, self.quota = core, capacity, reserve, quota
        self.pending = {}
        self.next_ticket = 0

    def receive(self, peer):
        if peer not in self.peers:
            raise ValueError("unknown configured peer")
        try:
            request = self.peers[peer].recv(len(REQUEST) + 1, socket.MSG_DONTWAIT)
        except BlockingIOError:
            return "EMPTY", None
        if request != REQUEST:
            return "INVALID", None

        counts = Counter(self.pending.values())
        if counts[peer] >= self.quota:
            return "PEER_QUOTA", None
        if len(self.pending) >= self.capacity:
            return "POOL_FULL", None
        bulk_slots = len(self.pending) - counts[self.core]
        if peer != self.core and bulk_slots >= self.capacity - self.reserve:
            return "CORE_RESERVED", None
        if self.next_ticket == (1 << 64) - 1:
            return "TICKETS_EXHAUSTED", None
        self.next_ticket += 1
        self.pending[self.next_ticket] = peer
        return "ADMITTED", self.next_ticket

    def complete(self, ticket):
        if type(ticket) is not int or ticket not in self.pending:
            raise ValueError("unknown pending ticket")
        return self.pending.pop(ticket)
