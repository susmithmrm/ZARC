# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Generate a bounded route table for offline thermal reference observations."""

from collections import deque
from hashlib import sha256
import json
import re

from lab_recording import require, validate
from reference_lab import verify_oracle

CLOCK_MAX = (1 << 64) - 1
ENDPOINT = re.compile(r"[a-z][a-z0-9_-]{0,31}")
AUTHORITY = "recorded-observation-only"


def integer(value, low, high):
    return type(value) is int and low <= value <= high


def generate(spec):
    require(type(spec) is dict and set(spec) == {"schema", "revision", "source", "routes"}
            and integer(spec["schema"], 1, 1) and integer(spec["revision"], 1, 65535)
            and spec["source"] == "thermal-reference", "mapping identity")
    routes = spec["routes"]
    require(type(routes) is list and 1 <= len(routes) <= 8, "route count")
    for route in routes:
        require(type(route) is dict and set(route) == {
            "sink", "conversion", "freshness_ms", "authority", "capacity", "full_policy"
        }, "route shape")
        require(type(route["sink"]) is str and ENDPOINT.fullmatch(route["sink"])
                and route["sink"] != spec["source"], "sink identity")
        require(route["conversion"] in ("mC", "uC") and route["authority"] == AUTHORITY
                and route["full_policy"] == "reject-new"
                and integer(route["capacity"], 1, 16)
                and integer(route["freshness_ms"], 1, 60000), "route policy")
    require(len({route["sink"] for route in routes}) == len(routes), "duplicate sink")
    canonical = {**spec, "routes": sorted(routes, key=lambda route: route["sink"])}
    return json.dumps(canonical, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")


class Router:
    def __init__(self, spec):
        table = generate(spec)
        self.mapping = sha256(table).hexdigest()
        self.routes = {r["sink"]: r for r in json.loads(table)["routes"]}
        self.queues = {sink: deque() for sink in self.routes}
        self.sink_epochs = {sink: 0 for sink in self.routes}
        self.source_epoch = 0
        self.clock = None
        self.record = None
        self.last = -1

    def _time(self, now):
        require(integer(now, 0, CLOCK_MAX) and (self.clock is None or now >= self.clock),
                "caller receipt clock")
        self.clock = now

    def start_source(self, record):
        validate(record)
        verify_oracle(record["frames"], record["scenario"])
        require(self.source_epoch < CLOCK_MAX, "source epoch exhausted")
        self.record = tuple(dict(frame) for frame in record["frames"])
        self.last = -1
        self.source_epoch += 1
        for queue in self.queues.values():
            queue.clear()
        return self.source_epoch

    def start_sink(self, sink):
        require(type(sink) is str and sink in self.routes, "undeclared sink")
        require(self.sink_epochs[sink] < CLOCK_MAX, "sink epoch exhausted")
        self.sink_epochs[sink] += 1
        self.queues[sink].clear()
        return self.sink_epochs[sink]

    def _expire(self, sink, now):
        queue = self.queues[sink]
        freshness = self.routes[sink]["freshness_ms"]
        count = 0
        while queue and now - queue[0]["received_ms"] > freshness:
            queue.popleft()
            count += 1
        return count

    def offer(self, source_epoch, mapping, generation, now):
        require(integer(source_epoch, 1, CLOCK_MAX) and integer(generation, 0, 119), "observation identity")
        self._time(now)
        if mapping != self.mapping:
            return {"status": "MAPPING_MISMATCH"}
        if self.record is None or source_epoch != self.source_epoch:
            return {"status": "UNAVAILABLE_SOURCE"}
        if generation >= len(self.record) or generation <= self.last:
            return {"status": "UNAVAILABLE_GENERATION"}
        self.last = generation
        frame = self.record[generation]
        delivery = {}
        for sink, policy in self.routes.items():
            queue = self.queues[sink]
            expired = self._expire(sink, now)
            if not self.sink_epochs[sink]:
                status = "UNAVAILABLE_SINK"
            elif len(queue) >= policy["capacity"]:
                status = "DROPPED_FULL"
            else:
                quality = "RECORDED" if frame["input_quality"] == 1 else "UNAVAILABLE"
                value = frame["temperature_mc"] if quality == "RECORDED" else None
                if value is not None and policy["conversion"] == "uC":
                    value *= 1000
                queue.append({"generation": generation, "received_ms": now, "source_epoch": source_epoch,
                              "sink_epoch": self.sink_epochs[sink], "quality": quality, "value": value,
                              "unit": policy["conversion"], "authority": AUTHORITY})
                status = "QUEUED"
            delivery[sink] = {"status": status, "expired": expired}
        return {"status": "ROUTED", "delivery": delivery}

    def poll(self, sink, epoch, mapping, now):
        require(type(sink) is str and sink in self.routes and integer(epoch, 1, CLOCK_MAX),
                "sink identity")
        self._time(now)
        if mapping != self.mapping:
            return {"status": "MAPPING_MISMATCH", "sample": None}
        if self.sink_epochs[sink] != epoch:
            return {"status": "UNAVAILABLE_SINK", "sample": None}
        expired = self._expire(sink, now)
        queue = self.queues[sink]
        return {"status": "DELIVERED" if queue else "EMPTY", "expired": expired,
                "sample": queue.popleft() if queue else None}
