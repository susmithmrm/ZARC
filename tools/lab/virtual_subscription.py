"""Read-only, serialized virtual-lab subscription consumer.

Uses the existing barrier/event semantics through an injected, pre-authorized
fixture. No network listener, command path, scheduler, or physical authority.
"""
from dataclasses import dataclass

MAX_U64 = (1 << 64) - 1
MAX_CAPABILITIES = 8
MAX_POLL_EVENTS = 8
FIELDS = {"status", "sequence", "capability", "value", "quality", "ready",
          "generation", "sample_tick", "source_sequence", "boot", "session"}


def uint(value, maximum=MAX_U64):
    return type(value) is int and 0 <= value <= maximum


@dataclass(frozen=True)
class Observation:
    capability: int
    value: int
    quality: int
    ready: bool
    boot: int
    session: int
    sequence: int
    generation: int
    source_sequence: int
    sample_tick: int
    received_tick: int
    schema: int = 1
    provenance: str = "virtual_lab_only"
    unit: str = "zarc_value_enum"
    receive_timebase: str = "caller_logical_tick"
    source_timebase: str = "UNALLOCATED"
    uncertainty: None = None
    desired: None = None


class Subscription:
    """One subscriber and one existing source cursor; caller serializes access.

    A new barrier is explicit after a gap, refusal or producer restart.
    No successful delivery is inferred from silence or an unavailable sample.
    """

    def __init__(self, source, capabilities):
        if (not isinstance(capabilities, tuple) or not 1 <= len(capabilities) <= MAX_CAPABILITIES
                or any(not uint(c, (1 << 32)-1) or not c for c in capabilities)
                or len(set(capabilities)) != len(capabilities)):
            raise ValueError("invalid capability allocation")
        self._source = source
        self._capabilities = frozenset(capabilities)
        self._state = "CLOSED"
        self._cursor = None
        self._epoch = None
        self._tick = None
        self._last = {}
        self._counts = dict(barriers=0, events=0, empty=0, gaps=0, refusals=0,
                            invalid=0, unavailable=0, highwater=0)

    @property
    def state(self):
        return self._state

    def metrics(self):
        return dict(self._counts, state=self._state, cursor=self._cursor,
                    tracked_capabilities=len(self._last), provenance="virtual_lab_only",
                    cpu=None, ram_bytes=None, flash_bytes=None, energy=None,
                    resource_reason="not measured by subscription consumer")

    def _count(self, name):
        self._counts[name] = min(MAX_U64, self._counts[name]+1)

    def _time(self, tick):
        if not uint(tick) or (self._tick is not None and tick < self._tick):
            raise ValueError("invalid or regressing logical receive tick")
        self._tick = tick

    def _fail(self, state, counter):
        self._count(counter)
        self._state = state
        self._cursor = None
        self._epoch = None
        self._last.clear()

    def close(self):
        self._state = "CLOSED"
        self._cursor = None
        self._epoch = None
        self._last.clear()

    def _decode(self, row, tick):
        if not isinstance(row, dict) or set(row) != FIELDS or row["status"] != "COMPLETED":
            raise ValueError("invalid observation fields")
        if (not uint(row["capability"], (1 << 32)-1)
                or row["capability"] not in self._capabilities
                or not uint(row["value"], 3) or not uint(row["quality"], 3)
                or type(row["ready"]) is not bool
                or any(not uint(row[k]) for k in ("boot", "session", "sequence",
                             "generation", "sample_tick", "source_sequence"))
                or not row["boot"] or not row["session"]):
            raise ValueError("invalid observation identity or type")
        return Observation(**{k: row[k] for k in FIELDS - {"status"}}, received_tick=tick)

    def _result(self, row):
        if not isinstance(row, dict):
            raise ValueError("invalid result")
        return row.get("status")

    def open(self, capability, tick):
        if not uint(capability, (1 << 32)-1) or capability not in self._capabilities:
            raise ValueError("unallocated barrier capability")
        if self._state == "ACTIVE":
            raise RuntimeError("close active subscription before a new barrier")
        self._time(tick)
        try:
            row = self._source.subscribe(capability)
            status = self._result(row)
            if status != "COMPLETED":
                self._noncompleted(status)
                return None
            event = self._decode(row, tick)
            if event.capability != capability:
                raise ValueError("barrier capability mismatch")
        except (OSError, TimeoutError):
            self._fail("UNAVAILABLE", "unavailable")
            return None
        except (ValueError, TypeError):
            self._fail("INVALID", "invalid")
            return None
        self._state = "ACTIVE"
        self._cursor = event.sequence
        self._epoch = (event.boot, event.session)
        self._last = {event.capability: event}
        self._count("barriers")
        return event

    def _noncompleted(self, status):
        if status == "DENIED":
            self._fail("REFUSED", "refusals")
        elif status == "UNKNOWN_OUTCOME":
            self._fail("GAP", "gaps")
        elif status in ("UNAVAILABLE", "BUSY"):
            self._fail("UNAVAILABLE", "unavailable")
        else:
            self._fail("INVALID", "invalid")

    def poll(self, tick, limit=MAX_POLL_EVENTS):
        if not uint(limit, MAX_POLL_EVENTS) or not limit:
            raise ValueError("invalid poll budget")
        self._time(tick)
        if self._state != "ACTIVE":
            return ()
        delivered = []
        for _ in range(limit):
            try:
                row = self._source.event(self._cursor, boot=self._epoch[0], session=self._epoch[1])
                status = self._result(row)
                if status == "BUSY":
                    self._count("empty")
                    break
                if status != "COMPLETED":
                    self._noncompleted(status)
                    break
                event = self._decode(row, tick)
                if ((event.boot,event.session) != self._epoch
                        or self._cursor == MAX_U64 or event.sequence != self._cursor+1):
                    self._fail("GAP", "gaps")
                    break
                previous = self._last.get(event.capability)
                if previous is not None and (event.generation < previous.generation
                        or event.source_sequence < previous.source_sequence
                        or event.sample_tick < previous.sample_tick):
                    self._fail("GAP", "gaps")
                    break
                self._cursor = event.sequence
                self._last[event.capability] = event
                delivered.append(event)
                self._count("events")
            except (OSError, TimeoutError):
                self._fail("UNAVAILABLE", "unavailable")
                break
            except (ValueError, TypeError):
                self._fail("INVALID", "invalid")
                break
        self._counts["highwater"] = max(self._counts["highwater"], len(delivered))
        return tuple(delivered)
