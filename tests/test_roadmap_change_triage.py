# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from roadmap_change_triage import TABLES, report

TOOL = ROOT / "tools/roadmap_change_triage.py"


class ChangeTriage(unittest.TestCase):
    def source(self):
        git = ["git", "-C", str(ROOT)]
        rev = subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip()
        return {n: subprocess.check_output([*git, "show", f"{rev}:docs/requirements-v2/{n}"])
                for n in TABLES}, rev

    def test_cli_executes_exact_canonical_tables(self):
        output = subprocess.check_output([sys.executable, str(TOOL)], text=True, timeout=15)
        data = json.loads(output)
        _, rev = self.source()
        self.assertEqual(data["revision"], rev)
        self.assertEqual(len(data["input_sha256"]), 5)
        self.assertEqual([x["proposal"] for x in data["cases"]], ["REUSE", "DEFER", "DEVELOP"])
        for case in data["cases"]:
            with self.subTest(case=case["id"]):
                self.assertTrue(case["hypothetical"])
                self.assertTrue(case["potential_review_requirements"])
                self.assertEqual(case["decision_review"], "OPEN")
                self.assertEqual(case["mandatory_core_change"], "UNASSESSED")
                self.assertFalse(case["actual_change_confirmed"])
                self.assertFalse(case["baseline_change_authorized"])

    def test_refuses_missing_need_reverse_trace(self):
        tables, rev = self.source()
        name = "NEED-TRACE.csv"
        decoded = tables[name].splitlines(keepends=True)
        tables[name] = b"".join(row for row in decoded if not row.startswith(b'"N12",'))
        with self.assertRaisesRegex(ValueError, "unknown exercise provenance"):
            report(tables, rev)


if __name__ == "__main__":
    unittest.main()
