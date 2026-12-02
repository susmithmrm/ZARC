# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import json
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from seeded_native import parse_output,SEEDS
from seeded_reference import expected_inputs
from reference_lab import EXPECTED
from lab_recording import SCENARIOS

def fixture():
    lines=[]
    for seed in SEEDS:
        for s in SCENARIOS:
            demand,fault=EXPECTED[s]
            for i,f in enumerate(expected_inputs(seed,s)):
                lines.append(f"ZARC_SEEDED {seed} {s} "+json.dumps(dict(f,simulated_demand_permille=demand[i],fault=fault[i])))
    return lines

class Native(unittest.TestCase):
    def test_parser(self):
        lines=fixture();good="\n".join(lines+["ZARC_SEEDED_COMPLETE"])
        self.assertEqual(len(parse_output(good)),12)
        for bad in (lines,lines[1:]+["ZARC_SEEDED_COMPLETE"],lines+[lines[0],"ZARC_SEEDED_COMPLETE"],
                    lines+["ZARC_SEEDED_COMPLETE",lines[0]],lines+["ZARC_SEEDED_COMPLETE","ZARC_SEEDED_COMPLETE"]):
            with self.assertRaises(ValueError):parse_output("\n".join(bad))
if __name__=="__main__":unittest.main()
