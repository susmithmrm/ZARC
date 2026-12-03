# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT

from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from observation_route import AUTHORITY, Router, generate
from reference_lab import run


class RoutingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = run(BINARY, "invalid")

    def setUp(self):
        def policy(sink, conversion, capacity):
            return dict(sink=sink, conversion=conversion, capacity=capacity,
                        freshness_ms=5, authority=AUTHORITY, full_policy="reject-new")
        self.spec = dict(schema=1, revision=3, source="thermal-reference",
                         routes=[policy("monitor", "mC", 1), policy("archive", "uC", 2)])
        self.router = Router(self.spec)
        self.source = self.router.start_source(self.record)
        self.monitor = self.router.start_sink("monitor")
        self.archive = self.router.start_sink("archive")

    def test_generated_identity_and_policy_rejection(self):
        reversed_spec = {**self.spec, "routes": self.spec["routes"][::-1]}
        self.assertEqual(generate(self.spec), generate(reversed_spec))
        self.assertNotEqual(self.router.mapping, Router({**self.spec, "revision": 4}).mapping)
        for key, value in (("authority", "write"), ("freshness_ms", True),
                           ("full_policy", "drop-old"), ("conversion", "C")):
            invalid = deepcopy(self.spec)
            invalid["routes"][0][key] = value
            with self.assertRaises(ValueError):
                generate(invalid)
        invalid = deepcopy(self.spec)
        invalid["routes"].append(invalid["routes"][0])
        with self.assertRaises(ValueError):
            generate(invalid)

    def test_mapping_quality_conversion_overload_and_freshness(self):
        r, m = self.router, self.router.mapping
        self.assertEqual(r.offer(self.source, "different-mapping", 0, 0)["status"], "MAPPING_MISMATCH")
        self.assertEqual(r.offer(self.source, m, 0, 0)["delivery"]["monitor"]["status"], "QUEUED")
        self.assertEqual(r.offer(self.source, m, 1, 1)["delivery"]["monitor"]["status"], "DROPPED_FULL")
        for sink, epoch, expected in (("monitor", self.monitor, 20000), ("archive", self.archive, 20000000)):
            sample = r.poll(sink, epoch, m, 5)["sample"]
            self.assertEqual((sample["value"], sample["authority"]), (expected, AUTHORITY))
        self.assertEqual(r.poll("archive", self.archive, m, 7), {"status":"EMPTY", "expired":1, "sample":None})
        self.assertEqual(r.offer(self.source, m, 3, 8)["delivery"]["monitor"]["status"], "QUEUED")
        sample = r.poll("monitor", self.monitor, m, 8)["sample"]
        self.assertEqual((sample["quality"], sample["value"]), ("UNAVAILABLE", None))
        self.assertEqual(r.offer(self.source, m, 3, 8)["status"], "UNAVAILABLE_GENERATION")
        with self.assertRaises(ValueError):
            r.poll("monitor", self.monitor, m, 7)

    def test_independent_sink_restart_and_source_purge(self):
        r, m = self.router, self.router.mapping
        r.offer(self.source, m, 0, 0)
        new_monitor = r.start_sink("monitor")
        self.assertEqual(r.poll("monitor", self.monitor, m, 1)["status"], "UNAVAILABLE_SINK")
        self.assertEqual(r.poll("monitor", new_monitor, m, 1)["status"], "EMPTY")
        self.assertEqual(r.poll("archive", self.archive, m, 1)["sample"]["generation"], 0)
        r.offer(self.source, m, 1, 1)
        new_source = r.start_source(self.record)
        self.assertEqual(r.poll("archive", self.archive, m, 2)["status"], "EMPTY")
        self.assertEqual(r.poll("monitor", new_monitor, m, 2)["status"], "EMPTY")
        self.assertEqual(r.offer(self.source, m, 2, 2)["status"], "UNAVAILABLE_SOURCE")
        r.offer(new_source, m, 0, 3)
        sample = r.poll("archive", self.archive, m, 3)["sample"]
        self.assertEqual((sample["source_epoch"], sample["sink_epoch"]), (new_source, self.archive))


if __name__ == "__main__":
    BINARY = Path(sys.argv.pop(1))
    unittest.main()
