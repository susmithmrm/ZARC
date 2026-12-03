# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Observe declared synthetic endpoint spans without aligning endpoint clocks."""

import argparse
import json
import re
import sys

MAX_BYTES = 65536
MAX_SPANS = 128
MAX_TICK = (1 << 64) - 1
TOKEN = re.compile(r"[A-Za-z0-9_-]{1,48}")
FIELDS = {"trace", "endpoint", "epoch", "sequence", "tick", "uncertainty"}
ENDPOINTS = ("controller", "peer")


def correlate(rows):
    if type(rows) is not list or len(rows) > MAX_SPANS:
        raise ValueError("span inventory")
    active = {}
    retained = set()
    traces = {}
    gaps = []
    restarts = []
    for row in rows:
        if type(row) is not dict or set(row) != FIELDS:
            raise ValueError("span fields")
        endpoint = row["endpoint"]
        if endpoint not in ENDPOINTS:
            raise ValueError("unexpected endpoint")
        for field in ("epoch", "trace"):
            if type(row[field]) is not str or TOKEN.fullmatch(row[field]) is None:
                raise ValueError("span identity")
        for field in ("sequence", "tick", "uncertainty"):
            if type(row[field]) is not int or not 0 <= row[field] <= MAX_TICK:
                raise ValueError("span numeric bounds")
        epoch, seq, tick = row["epoch"], row["sequence"], row["tick"]
        prior = active.get(endpoint)
        if prior is not None and prior[0] == epoch:
            if seq <= prior[1] or tick < prior[2]:
                raise ValueError("endpoint sequence or local clock rollback")
            first = prior[1] + 1
        else:
            if (endpoint, epoch) in retained:
                raise ValueError("retired epoch")
            retained.add((endpoint, epoch))
            first = 0
            if prior is not None:
                restarts.append({"endpoint": endpoint, "retired": prior[0], "active": epoch})
        trace = traces.setdefault(row["trace"], {})
        if endpoint in trace:
            raise ValueError("duplicate endpoint span for trace")
        if seq > first:
            gaps.append({"endpoint": endpoint, "epoch": epoch, "first": first, "last": seq - 1})
        active[endpoint] = epoch, seq, tick
        trace[endpoint] = {
            "epoch": epoch, "sequence": seq, "local_tick": tick,
            "local_uncertainty": row["uncertainty"],
        }
    return {
        "schema": 1,
        "clock_relationship": "UNSYNCHRONIZED",
        "traces": [
            {
                "trace": key,
                "spans": spans,
                "missing": [endpoint for endpoint in ENDPOINTS if endpoint not in spans],
            }
            for key, spans in sorted(traces.items())
        ],
        "sequence_gaps": gaps,
        "endpoint_restarts": restarts,
    }


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON field")
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    try:
        data = sys.stdin.buffer.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError("input byte limit")
        rows = json.loads(data.decode("utf-8"), object_pairs_hook=unique_fields)
        print(json.dumps(correlate(rows), sort_keys=True))
    except (ValueError, RecursionError):
        print("invalid bounded synthetic trace", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
