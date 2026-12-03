# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Bounded in-process byte transport contract; no physical or network I/O."""

from collections import deque
from dataclasses import dataclass
from enum import Enum
from typing import Protocol


class Status(str, Enum):
    READY = "READY"
    UNAVAILABLE = "UNAVAILABLE"
    STALE_SESSION = "STALE_SESSION"
    SENT = "SENT"
    RECEIVED = "RECEIVED"
    EMPTY = "EMPTY"
    FULL = "FULL"
    INVALID_PAYLOAD = "INVALID_PAYLOAD"


class Side(str, Enum):
    A = "A"
    B = "B"


@dataclass(frozen=True)
class Capabilities:
    frame_bytes: int
    slots_per_direction: int
    full_policy: str = "reject-new"
    blocking: bool = False


@dataclass(frozen=True)
class Result:
    status: Status
    payload: bytes | None = None


class TransportProvider(Protocol):
    @property
    def capabilities(self) -> Capabilities: ...
    def start(self) -> int: ...
    def stop(self, session: int) -> bool: ...
    def status(self, session: int) -> Status: ...
    def send(self, side: Side, session: int, payload: bytes) -> Result: ...
    def receive(self, side: Side, session: int) -> Result: ...


class LocalTransport:
    """Nonblocking FIFO on each direction; all calls share a trusted local owner."""

    def __init__(self, frame_bytes: int, slots_per_direction: int):
        if type(frame_bytes) is not int or not 1 <= frame_bytes <= 4096:
            raise ValueError("invalid maximum frame bytes")
        if type(slots_per_direction) is not int or not 1 <= slots_per_direction <= 64:
            raise ValueError("invalid queue depth")
        self._capabilities = Capabilities(frame_bytes, slots_per_direction)
        self._outbound: dict[Side, deque[bytes]] = {Side.A: deque(), Side.B: deque()}
        self._session = 0
        self._ready = False

    @property
    def capabilities(self) -> Capabilities:
        return self._capabilities

    def start(self) -> int:
        if self._ready:
            raise ValueError("transport already started")
        if self._session == (1 << 64) - 1:
            raise OverflowError("transport session identity exhausted")
        self._session += 1
        self._ready = True
        return self._session

    def stop(self, session: int) -> bool:
        if self.status(session) != Status.READY:
            return False
        for queue in self._outbound.values():
            queue.clear()
        self._ready = False
        return True

    def status(self, session: int) -> Status:
        if type(session) is not int or not 1 <= session < (1 << 64):
            raise ValueError("invalid transport session")
        if not self._ready:
            return Status.UNAVAILABLE
        if session != self._session:
            return Status.STALE_SESSION
        return Status.READY

    def send(self, side: Side, session: int, payload: bytes) -> Result:
        self._check_side(side)
        state = self.status(session)
        if state != Status.READY:
            return Result(state)
        if type(payload) is not bytes or not 1 <= len(payload) <= self.capabilities.frame_bytes:
            return Result(Status.INVALID_PAYLOAD)
        queue = self._outbound[side]
        if len(queue) == self.capabilities.slots_per_direction:
            return Result(Status.FULL)
        queue.append(payload)
        return Result(Status.SENT)

    def receive(self, side: Side, session: int) -> Result:
        self._check_side(side)
        state = self.status(session)
        if state != Status.READY:
            return Result(state)
        queue = self._outbound[Side.B if side is Side.A else Side.A]
        return Result(Status.RECEIVED, queue.popleft()) if queue else Result(Status.EMPTY)

    @staticmethod
    def _check_side(side: Side) -> None:
        if type(side) is not Side:
            raise ValueError("invalid transport side")
