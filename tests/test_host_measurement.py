# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
from statistics import median
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from host_measurement import measure
BINARY=Path(sys.argv.pop(1))
class Measurement(unittest.TestCase):
    def test_measure(self):
        r=measure(BINARY,4)
        self.assertEqual(len(r["samples_ns"]),4)
        self.assertEqual(r["max_observed_ns"],max(r["samples_ns"]))
        self.assertEqual(r["median_ns"],median(r["samples_ns"]))
        self.assertEqual(r["misses"],sum(x>1000000000 for x in r["samples_ns"]))
        self.assertFalse(r["qualification_asserted"])
        self.assertIn("power",r["unmeasured"])
    def test_bounds(self):
        for n in (0,1001,True):
            with self.assertRaises(ValueError):measure(BINARY,n)
if __name__=="__main__":unittest.main()
