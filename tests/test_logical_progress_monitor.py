# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from logical_progress_monitor import ActivationMonitor, Health, Plan, Timing


class LogicalProgressMonitorTests(unittest.TestCase):
    def setUp(self):
        self.monitor = ActivationMonitor(Plan(5, 6, 8))

    def test_exact_bounds_are_inclusive(self):
        self.assertEqual(self.monitor.observe(6), Health(Timing.PENDING, False, True))
        self.assertTrue(self.monitor.report("START", 6))
        self.assertEqual(self.monitor.observe(8), Health(Timing.PENDING, True, True))
        self.assertTrue(self.monitor.report("COMPLETE", 8))
        health = self.monitor.observe(9)
        self.assertEqual(health, Health(Timing.WITHIN_BOUNDS, True, True))
        self.assertFalse(health.degraded)

    def test_absence_needs_no_producer_callback(self):
        health = self.monitor.observe(7)
        self.assertEqual(health, Health(Timing.MISSED_ACTIVATION, False, True))
        self.assertTrue(health.degraded)
        self.assertTrue(self.monitor.report("START", 7))
        self.assertTrue(self.monitor.report("COMPLETE", 8))
        self.assertEqual(self.monitor.observe(8), Health(Timing.MISSED_ACTIVATION, True, True))

    def test_observer_jump_classifies_missing_activation_first(self):
        self.assertEqual(self.monitor.observe(100).timing, Timing.MISSED_ACTIVATION)

    def test_running_context_overrun_not_missing_activation(self):
        self.assertTrue(self.monitor.report("START", 5))
        self.assertEqual(self.monitor.observe(9), Health(Timing.DEADLINE_MISS, True, True))
        self.assertTrue(self.monitor.report("COMPLETE", 10))
        self.assertTrue(self.monitor.observe(10).degraded)

    def test_invalid_order_latches_separately_from_timing(self):
        self.assertFalse(self.monitor.report("COMPLETE", 5))
        self.assertTrue(self.monitor.report("START", 5))
        self.assertFalse(self.monitor.report("START", 5))
        self.assertTrue(self.monitor.report("COMPLETE", 6))
        self.assertFalse(self.monitor.report("COMPLETE", 7))
        health = self.monitor.observe(7)
        self.assertEqual(health, Health(Timing.WITHIN_BOUNDS, True, False))
        self.assertTrue(health.degraded)

    def test_early_start_does_not_count_as_liveness(self):
        self.assertFalse(self.monitor.report("START", 4))
        self.assertEqual(self.monitor.observe(7), Health(Timing.MISSED_ACTIVATION, False, False))

    def test_invalid_clocks_and_allocation_are_refused(self):
        for tick in (False, -1, 1 << 64, float("nan")):
            with self.subTest(tick=tick), self.assertRaises(ValueError):
                Plan(tick, 6, 8)
        with self.assertRaises(ValueError):
            Plan(6, 5, 8)
        self.monitor.observe(6)
        with self.assertRaises(ValueError):
            self.monitor.report("START", 5)
        with self.assertRaises(ValueError):
            self.monitor.report("RESET", 7)
        self.assertEqual(self.monitor.observe(6), Health(Timing.PENDING, False, True))


if __name__ == "__main__":
    unittest.main()
