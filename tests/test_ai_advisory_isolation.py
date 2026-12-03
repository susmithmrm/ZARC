# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import json
from pathlib import Path
import subprocess
import sys
import unittest

TOOL = Path(__file__).resolve().parents[1] / "tools/ai_advisory_isolation.py"
BINARY = Path(sys.argv.pop(1)).resolve()


class Isolation(unittest.TestCase):
    def test_actual_cli_keeps_controller_outputs(self):
        command = [sys.executable, str(TOOL), str(BINARY)]
        run = subprocess.run(command, capture_output=True, text=True, timeout=30)
        self.assertEqual(run.returncode, 0, run.stderr)
        report = json.loads(run.stdout)
        self.assertFalse(report["qualification_asserted"])
        for case in report["cases"]:
            with self.subTest(case=case["scenario"]):
                self.assertTrue(case["controller_completed_while_provider_blocked"])
                self.assertTrue(case["controller_record_equal_in_all_modes"])
                self.assertEqual(len(case["host_controller_record"]["frames"]), 5)
                verdicts = case["advisory_verdicts"]
                self.assertEqual(verdicts["valid"]["value"], "REVIEW_SAMPLE")
                self.assertEqual(verdicts["timed_out"]["status"], "TIMED_OUT")
                self.assertEqual(verdicts["overloaded"]["status"], "OVERLOADED")
                self.assertTrue(all(v["value"] is None for k, v in verdicts.items() if k != "valid"))
        self.assertEqual([x["scenario"] for x in report["cases"]], ["nominal", "invalid"])

    def test_refuses_missing_actual_binary(self):
        run = subprocess.run([sys.executable, str(TOOL), str(BINARY) + ".missing"],
                             capture_output=True, text=True, timeout=10)
        self.assertNotEqual(run.returncode, 0)
        self.assertFalse(run.stdout)


if __name__ == "__main__":
    unittest.main()
