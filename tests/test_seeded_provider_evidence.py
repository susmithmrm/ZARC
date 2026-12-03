# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from seeded_provider_evidence import oracle,CASES
from seeded_reference import expected_inputs
from reference_lab import EXPECTED

class Oracle(unittest.TestCase):
    def test_exact(self):
        for key,(seed,s) in CASES.items():
            demand,fault=EXPECTED[s]
            frames=[dict(f,simulated_demand_permille=demand[i],fault=fault[i]) for i,f in enumerate(expected_inputs(seed,s))]
            self.assertEqual(oracle(key,frames),frames)
            with self.assertRaises(ValueError):oracle(key,frames[:-1])
            frames[0]["temperature_mc"]+=1
            with self.assertRaises(ValueError):oracle(key,frames)
if __name__=="__main__":unittest.main()
