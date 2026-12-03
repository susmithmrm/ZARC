# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from observation_cohort_migration import allowed


class CohortPolicyTests(unittest.TestCase):
    def test_dependency_first_and_limited_windows(self):
        def row(gateway, edge):
            return {"gateway": {"schema": gateway}, "edge": {"schema": edge}}
        self.assertTrue(allowed(row(1, 1), "gateway"))
        self.assertFalse(allowed(row(1, 1), "edge"))
        self.assertTrue(allowed(row(2, 1), "edge"))
        self.assertFalse(allowed(row(2, 2), "edge"))
        self.assertFalse(allowed(row(1, 2), "gateway"))
        self.assertFalse(allowed(row(9, 1), "edge"))

    def test_missing_participant_blocks_both(self):
        for unit in ("gateway", "edge"):
            for g, e in ((None, 1), (2, None)):
                with self.subTest(unit=unit, g=g, e=e):
                    self.assertFalse(allowed({"gateway": {"schema": g}, "edge": {"schema": e}}, unit))


if __name__ == "__main__":
    unittest.main()
