# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import json
from pathlib import Path
import subprocess
import sys
import unittest

TOOL = Path(__file__).resolve().parents[1] / "tools/thermal_trace_cost.py"


class TraceCost(unittest.TestCase):
    def test_build_pair_and_exact_trace(self):
        run = subprocess.run([sys.executable, str(TOOL), "--pairs", "4"],
                             capture_output=True, text=True, timeout=90)
        self.assertEqual(run.returncode, 0, run.stderr)
        d = json.loads(run.stdout)
        self.assertFalse(d["qualification_asserted"])
        self.assertEqual(d["trace_on_bytes"], 100000)
        self.assertEqual(d["trace_off_bytes"], 0)
        self.assertNotEqual(d["binary_sha256"]["on"], d["binary_sha256"]["off"])
        self.assertGreaterEqual(d["gnu_size_on_minus_off"]["bss_bytes"], 4096)
        for i, pair in enumerate(d["raw_paired_samples"]):
            self.assertEqual(pair["order"], ["on", "off"] if i % 2 else ["off", "on"])
            self.assertEqual(pair["on"]["trace_bytes"], 100000)
            self.assertEqual(pair["off"]["trace_bytes"], 0)

    def test_unbounded_request_refused(self):
        run = subprocess.run([sys.executable, str(TOOL), "--pairs", "31"],
                             capture_output=True, text=True, timeout=5)
        self.assertEqual(run.returncode, 2)
        self.assertFalse(run.stdout)


if __name__ == "__main__":
    unittest.main()
