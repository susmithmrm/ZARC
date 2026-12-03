# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Bounded logical supervision of one expected activation on the observer clock."""
from dataclasses import dataclass
from enum import Enum


def _tick(value):
    if type(value) is not int or not 0 <= value <= (1 << 64) - 1:
        raise ValueError("observer tick must be an unsigned 64-bit integer")
    return value


class Timing(Enum):
    PENDING = "PENDING"
    WITHIN_BOUNDS = "WITHIN_BOUNDS"
    MISSED_ACTIVATION = "MISSED_ACTIVATION"
    DEADLINE_MISS = "DEADLINE_MISS"


@dataclass(frozen=True)
class Plan:
    release: int
    start_by: int
    complete_by: int

    def __post_init__(self):
        if not _tick(self.release) <= _tick(self.start_by) <= _tick(self.complete_by):
            raise ValueError("allocation must satisfy release <= start_by <= complete_by")


@dataclass(frozen=True)
class Health:
    timing: Timing
    liveness_observed: bool
    logical_progress_valid: bool

    @property
    def degraded(self):
        return not self.logical_progress_valid or self.timing in {
            Timing.MISSED_ACTIVATION, Timing.DEADLINE_MISS,
        }


class ActivationMonitor:
    """One observer-owned allocation. Events use receipt time, never sender time.

    A producer may be entirely absent: observation alone advances the model.
    The observer retains constant state and the first missed timing boundary.
    Equal ticks are allowed; a boundary is inclusive. Late receipts cannot
    erase a failure. No runtime enforcement or hardware action is implied.
    """

    def __init__(self, plan: Plan):
        if not isinstance(plan, Plan):
            raise TypeError("expected an observer-owned Plan")
        self._plan = plan
        self._clock = None
        self._start = None
        self._complete = None
        self._logical_valid = True
        self._miss = None

    def _advance(self, now):
        now = _tick(now)
        if self._clock is not None and now < self._clock:
            raise ValueError("observer clock regressed")
        self._clock = now
        if self._miss is None:
            if self._start is None and now > self._plan.start_by:
                self._miss = Timing.MISSED_ACTIVATION
            elif self._start is not None and self._complete is None and now > self._plan.complete_by:
                self._miss = Timing.DEADLINE_MISS
        return now

    def report(self, event, now):
        if event not in ("START", "COMPLETE"):
            raise ValueError("unknown progress event")
        now = self._advance(now)
        accepted = False
        if event == "START" and self._start is None and now >= self._plan.release:
            self._start = now
            accepted = True
        elif event == "COMPLETE" and self._start is not None and self._complete is None:
            self._complete = now
            accepted = True
        if not accepted:
            self._logical_valid = False
        return accepted

    def observe(self, now):
        self._advance(now)
        timing = self._miss
        if timing is None:
            timing = Timing.WITHIN_BOUNDS if self._complete is not None else Timing.PENDING
        return Health(timing, self._start is not None, self._logical_valid)
