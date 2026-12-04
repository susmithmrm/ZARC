# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from fault_tally_privacy import CAPACITY, FaultTally, PURPOSE, TTL_MS


class FaultTallyTest(unittest.TestCase):
    def setUp(self):
        self.tally = FaultTally()
        self.frame = {"fault": 7, "temperature_mc": 35000, "identity": "synthetic-canary"}

    def test_minimized_view_and_in_memory_expiry(self):
        self.assertEqual(self.tally.observe(self.frame, 0, PURPOSE, "fixture-collector"), "OBSERVED")
        self.assertEqual(self.tally.snapshot(TTL_MS - 1, PURPOSE, "fixture-reviewer"),
                         {"status": "SYNTHETIC_TALLY", "fault_sample_counts": {7: 1}})
        self.assertEqual(self.tally.snapshot(TTL_MS, PURPOSE, "fixture-reviewer"),
                         {"status": "SYNTHETIC_TALLY", "fault_sample_counts": {}})

    def test_wrong_role_and_purpose_are_excluded(self):
        self.assertEqual(self.tally.observe(self.frame, 0, "unsupported", "fixture-collector"), "OUT_OF_SCOPE")
        self.assertEqual(self.tally.observe(self.frame, 0, PURPOSE, "fixture-reviewer"), "OUT_OF_SCOPE")
        self.assertEqual(self.tally.snapshot(0, PURPOSE, "fixture-collector"), {"status": "NO_VIEW"})

    def test_capacity_and_clock_are_bounded(self):
        for _ in range(CAPACITY):
            self.assertEqual(self.tally.observe(self.frame, 1, PURPOSE, "fixture-collector"), "OBSERVED")
        self.assertEqual(self.tally.observe(self.frame, 1, PURPOSE, "fixture-collector"), "CAPACITY_REFUSED")
        with self.assertRaisesRegex(ValueError, "clock"):
            self.tally.snapshot(0, PURPOSE, "fixture-reviewer")


if __name__ == "__main__":
    unittest.main()
