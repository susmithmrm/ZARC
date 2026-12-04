# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Scope a public synthetic diagnostic tally to one declared purpose."""
import argparse
from collections import Counter, deque
import json
from pathlib import Path

from reference_lab import run


PURPOSE = "synthetic-fault-sample-count"
OWNER = "fixture-data-owner-placeholder"
MAX_CLOCK = 2**53 - 1
TTL_MS = 15
CAPACITY = 8


class FaultTally:
    def __init__(self):
        self._now = 0
        self._entries = deque()

    def _advance(self, now):
        if type(now) is not int or not self._now <= now <= MAX_CLOCK:
            raise ValueError("invalid or decreasing fixture receipt clock")
        self._now = now
        while self._entries and now - self._entries[0][0] >= TTL_MS:
            self._entries.popleft()

    def observe(self, frame, now, purpose, role):
        if purpose != PURPOSE or role != "fixture-collector":
            return "OUT_OF_SCOPE"
        if type(frame) is not dict or type(frame.get("fault")) is not int or not 0 <= frame["fault"] <= 9:
            raise ValueError("invalid diagnostic code")
        self._advance(now)
        if frame["fault"] == 0:
            return "NON_FAULT_EXCLUDED"
        if len(self._entries) >= CAPACITY:
            return "CAPACITY_REFUSED"
        # Deliberately never store frame identifiers, sample data or unrelated fields.
        self._entries.append((now, frame["fault"]))
        return "OBSERVED"

    def snapshot(self, now, purpose, role):
        if purpose != PURPOSE or role != "fixture-reviewer":
            return {"status": "NO_VIEW"}
        self._advance(now)
        counts = Counter(code for _, code in self._entries)
        return {"status": "SYNTHETIC_TALLY", "fault_sample_counts": dict(sorted(counts.items()))}


def observe_actual(binary):
    evidence = run(binary, "stale")
    frames = evidence["frames"]
    tally = FaultTally()
    suppressed = tally.observe(frames[-1], 0, "customer-fleet-export", "fixture-collector")
    if suppressed != "OUT_OF_SCOPE":
        raise ValueError("out-of-scope fixture observation was not rejected")
    outcomes = [tally.observe(frame, frame["now_ms"], PURPOSE, "fixture-collector") for frame in frames]
    blocked = tally.snapshot(40, PURPOSE, "fixture-collector")
    initial = tally.snapshot(40, PURPOSE, "fixture-reviewer")
    first_expiry = tally.snapshot(45, PURPOSE, "fixture-reviewer")
    final = tally.snapshot(55, PURPOSE, "fixture-reviewer")
    expected = [
        {"status": "NO_VIEW"},
        {"status": "SYNTHETIC_TALLY", "fault_sample_counts": {7: 2}},
        {"status": "SYNTHETIC_TALLY", "fault_sample_counts": {7: 1}},
        {"status": "SYNTHETIC_TALLY", "fault_sample_counts": {}},
    ]
    if [blocked, initial, first_expiry, final] != expected:
        raise ValueError("unexpected minimized or expired result")
    return {"scope": "public-synthetic-host-only", "purpose": PURPOSE,
            "declared_owner": OWNER, "retention_bound_logical_ms": TTL_MS,
            "source_checkout": evidence["source_commit"], "source_binary_sha256": evidence["binary_sha256"],
            "out_of_scope_result": suppressed, "admission": outcomes,
            "observed_dispositions": [blocked, initial, first_expiry, final],
            "host_export": "NOT_IMPLEMENTED", "privacy_policy_approval": "OPEN"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path, help="trusted locally built thermal recorder")
    args = parser.parse_args()
    print(json.dumps(observe_actual(args.binary), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
