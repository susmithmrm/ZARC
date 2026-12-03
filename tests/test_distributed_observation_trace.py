# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT

import json
from pathlib import Path
import subprocess
import sys
import unittest

TOOL = Path(__file__).resolve().parents[1] / "tools" / "distributed_observation_trace.py"


def span(trace, endpoint, epoch, sequence, tick, uncertainty=2):
    return dict(trace=trace, endpoint=endpoint, epoch=epoch, sequence=sequence,
                tick=tick, uncertainty=uncertainty)


def run(rows=None, data=None):
    if data is None:
        data = json.dumps(rows).encode("utf-8")
    return subprocess.run([sys.executable, str(TOOL)], input=data, capture_output=True)


class TraceTests(unittest.TestCase):
    def test_loss_and_restart_with_incomparable_clocks(self):
        result = run([
            span("a", "controller", "c0", 0, 1000),
            span("a", "peer", "p0", 0, 10, 7),
            span("b", "controller", "c0", 2, 1020),
            span("c", "peer", "p1", 0, 1),
            span("c", "controller", "c0", 3, 1030),
        ])
        self.assertEqual(result.returncode, 0, result.stderr)
        evidence = json.loads(result.stdout)
        self.assertEqual(evidence["clock_relationship"], "UNSYNCHRONIZED")
        a, b, c = evidence["traces"]
        self.assertEqual(a["missing"], [])
        self.assertEqual(a["spans"]["peer"],
                         {"epoch": "p0", "local_tick": 10, "local_uncertainty": 7, "sequence": 0})
        self.assertEqual(b["missing"], ["peer"])
        self.assertEqual(c["spans"]["peer"]["epoch"], "p1")
        self.assertEqual(c["missing"], [])
        self.assertEqual(evidence["sequence_gaps"],
                         [{"endpoint": "controller", "epoch": "c0", "first": 1, "last": 1}])
        self.assertEqual(evidence["endpoint_restarts"],
                         [{"endpoint": "peer", "retired": "p0", "active": "p1"}])
        self.assertNotIn("latency", result.stdout.decode())

    def test_refusals_never_publish_partial_evidence(self):
        first = span("a", "controller", "c0", 0, 10)
        for rows in (
            [first, span("a", "controller", "c0", 1, 11)],
            [first, span("b", "controller", "c0", 0, 11)],
            [first, span("b", "controller", "c0", 1, 9)],
            [first, span("b", "controller", "c1", 0, 0), span("c", "controller", "c0", 1, 11)],
            [dict(first, sequence=True)], [dict(first, tick=1 << 64)],
            [dict(first, additional="not an admitted field")],
            [dict(first, endpoint="host")], [dict(first, epoch="")],
            [first] * 129,
        ):
            with self.subTest(rows=rows[:3]):
                result = run(rows)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual(result.stdout, b"")

    def test_gap_cannot_force_expanded_output(self):
        result = run([span("a", "peer", "p1", (1 << 64) - 1, 1)])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["sequence_gaps"], [
            {"endpoint": "peer", "epoch": "p1", "first": 0, "last": (1 << 64) - 2},
        ])

    def test_json_limits_and_duplicate_key(self):
        for data in (b" " * 65537, b"[" * 1500, b'[{"epoch":"a","epoch":"b"}]', b"\xff"):
            result = run(data=data)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, b"")


if __name__ == "__main__":
    unittest.main()
