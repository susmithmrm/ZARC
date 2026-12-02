"""Preparation checks are not independent review or product acceptance."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools/review_readiness.py"

class ReadinessTest(unittest.TestCase):
    def test_preparation_reports_but_refuses_release(self):
        normal = subprocess.run([sys.executable, str(TOOL)], check=True,
                                capture_output=True, text=True)
        result = json.loads(normal.stdout)
        self.assertFalse(result["freeze_eligible"])
        self.assertFalse(result["qualification_asserted"])
        self.assertEqual(sum(result["review_status"].values()), result["requirements"])
        self.assertEqual(sum(result["implementation_mapping"].values()), result["requirements"])
        self.assertTrue(result["freeze_blockers"])
        blocked = subprocess.run([sys.executable, str(TOOL), "--require-ready"],
                                 capture_output=True, text=True)
        self.assertEqual(blocked.returncode, 1)
        self.assertFalse(json.loads(blocked.stdout)["freeze_eligible"])

if __name__ == "__main__":
    unittest.main()
