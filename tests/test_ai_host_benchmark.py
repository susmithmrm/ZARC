# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from ai_host_benchmark import benchmark


class HostBenchmark(unittest.TestCase):
    def test_measurement_with_pinned_outputs(self):
        r = benchmark(3)
        self.assertEqual(len(r["wall_ns_per_batch"]), 3)
        self.assertEqual(r["observations_per_batch"], 49)
        self.assertEqual(r["numeric_failures"], 0)
        self.assertEqual(r["task_mismatches"], 0)
        self.assertGreater(r["wall_ns_min"], 0)
        self.assertGreater(r["traced_python_allocation_peak_bytes_separate_batch"], 0)
        self.assertIsNone(r["energy_per_inference"])
        self.assertFalse(r["mlperf_submission"])

    def test_run_bounds(self):
        for bad in (False, 1, 101):
            with self.assertRaises(ValueError):
                benchmark(bad)


if __name__ == "__main__":
    unittest.main()
