# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from native_context_inventory import reconcile

TRACE = """ZARC_CTX_ROW before M 0 zarc_monitor
ZARC_CTX_ROW before U -1 idle
ZARC_CTX_TOTAL before 2
ZARC_CTX_ROW active M 0 zarc_monitor
ZARC_CTX_ROW active W 5 zarc_worker
ZARC_CTX_ROW active U -1 idle
ZARC_CTX_TOTAL active 3
ZARC_CTX_ROW after M 0 zarc_monitor
ZARC_CTX_ROW after U -1 idle
ZARC_CTX_TOTAL after 2
ZARC_CTX_STACK worker 2048
"""


class InventoryTests(unittest.TestCase):
    def test_retains_unresolved_rows(self):
        report = reconcile(TRACE)
        self.assertEqual(report["unreconciled_rows"]["active"][0]["name"], "idle")
        self.assertEqual(report["fixture_worker"]["deadline"], "UNALLOCATED")
        self.assertEqual(report["approval"], "OPEN")

    def test_refuses_wrong_worker_priority(self):
        with self.assertRaisesRegex(ValueError, "worker identity or priority"):
            reconcile(TRACE.replace(" W 5 ", " W 4 "))

    def test_refuses_missing_or_duplicate_worker(self):
        row = "ZARC_CTX_ROW active W 5 zarc_worker\n"
        for changed in (
            TRACE.replace(row, "").replace("active 3", "active 2"),
            TRACE.replace(row, row * 2).replace("active 3", "active 4"),
        ):
            with self.assertRaisesRegex(ValueError, "worker identity or priority"):
                reconcile(changed)

    def test_refuses_incomplete_or_duplicate_totals(self):
        line = "ZARC_CTX_TOTAL before 2\n"
        for changed in (TRACE.replace(line, ""), TRACE.replace(line, line * 2)):
            with self.assertRaises(ValueError):
                reconcile(changed)

    def test_refuses_underprovisioned_stack(self):
        with self.assertRaisesRegex(ValueError, "declared fixture worker stack"):
            reconcile(TRACE.replace("2048", "1024"))


if __name__ == "__main__":
    unittest.main()
