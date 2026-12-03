# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from ai_score_drift import Monitor, replay, MAX_SAMPLES


class Drift(unittest.TestCase):
    def test_detect_and_recover(self):
        r = replay()
        self.assertEqual([x["drift"] for x in r["summaries"]], [False, True, False])
        self.assertEqual([x["high_scores"] for x in r["summaries"]], [4, 12, 4])
        self.assertEqual(r["detection_delay_samples"], 16)

    def test_reject_without_state_mutation(self):
        m = Monitor()
        for bad in (True, -1, 1001, 0.1):
            with self.assertRaises(ValueError):
                m.offer(bad)
        self.assertEqual(vars(m), dict(seen=0, count=0, high=0))
        m.seen = MAX_SAMPLES
        with self.assertRaises(ValueError):
            m.offer(950)

    def test_state_stays_bounded(self):
        m = Monitor()
        for _ in range(4096):
            m.offer(500)
            self.assertLess(m.count, 16)
            self.assertLessEqual(m.high, m.count)
        self.assertEqual(set(vars(m)), {"seen", "count", "high"})


if __name__ == "__main__":
    unittest.main()
