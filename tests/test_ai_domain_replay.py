# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from ai_domain_replay import classify, run


class DomainReplay(unittest.TestCase):
    def test_exact_dispositions(self):
        r = run()
        self.assertTrue(r["fixture_passed"])
        self.assertEqual(len(r["cases"]), 7)
        self.assertEqual(r["fallback_count"], 4)

    def test_unavailable_never_calls_model(self):
        with patch("ai_domain_replay.converted", side_effect=AssertionError):
            for values, quality in ((None, "GOOD"), ((6, 0), "GOOD"), ((0, 0), "DEGRADED")):
                self.assertIsNone(classify(values, quality)[1])


if __name__ == "__main__":
    unittest.main()
