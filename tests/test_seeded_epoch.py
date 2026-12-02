# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from seeded_reference import run,expected_inputs
from ordered_observation import OrderedObservation,MAX
from lab_recording import SCENARIOS
BINARY=Path(sys.argv.pop(1))
class Reference(unittest.TestCase):
    def test_seed(self):
        for s in SCENARIOS:
            for seed in (0,1,2**32-1):
                self.assertEqual(run(BINARY,seed,s),run(BINARY,seed,s))
            self.assertNotEqual(run(BINARY,0,s)["frames"],run(BINARY,1,s)["frames"])
        for seed in (-1,True,2**32):
            with self.assertRaises(ValueError):expected_inputs(seed,"nominal")
    def test_epoch(self):
        g=OrderedObservation();a="a"*32;b="b"*32
        self.assertEqual(g.observe(a,0,0),"UNADMITTED_EPOCH")
        g.admit(a)
        for args,want in (((a,3,10),"OBSERVED"),((a,3,11),"DUPLICATE"),
                          ((a,2,12),"STALE_SEQUENCE"),((a,4,9),"STALE_TIME"),
                          ((a,MAX,12),"OBSERVED"),((a,0,13),"STALE_SEQUENCE"),
                          ((b,0,0),"UNADMITTED_EPOCH")):
            self.assertEqual(g.observe(*args),want)
        g.admit(b);self.assertEqual(g.observe(b,0,0),"OBSERVED")
        self.assertEqual(g.observe(a,MAX,14),"UNADMITTED_EPOCH")
        with self.assertRaises(ValueError):g.admit(a)
        with self.assertRaises(ValueError):g.observe(b,True,1)
if __name__=="__main__":unittest.main()
