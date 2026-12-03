# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import json
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from renode_reference import compare_seeded
from seeded_native import SEEDS
from seeded_reference import run
from lab_recording import SCENARIOS
BINARY=Path(sys.argv.pop(1))

class SeededRenode(unittest.TestCase):
    def test_seeded_comparison(self):
        records={(seed,s):run(BINARY,seed,s) for seed in SEEDS for s in SCENARIOS}
        lines=[f"ZARC_SEEDED {seed} {s} "+json.dumps(f) for (seed,s),r in records.items() for f in r["frames"]]
        raw="\n".join(lines+["ZARC_SEEDED_COMPLETE","PROJECT EXECUTION SUCCESSFUL"])
        self.assertEqual(len(compare_seeded(raw,records)),12)
        for bad in (raw.replace("PROJECT EXECUTION SUCCESSFUL",""),"\n".join(raw.splitlines()[1:]),raw.replace("ZARC_SEEDED_COMPLETE","")):
            with self.assertRaises(ValueError):compare_seeded(bad,records)
        first=dict(records[(0,"nominal")]["frames"][0])
        first["temperature_mc"]+=1
        changed=lines[:]
        changed[0]="ZARC_SEEDED 0 nominal "+json.dumps(first)
        with self.assertRaises(ValueError):compare_seeded("\n".join(changed+["ZARC_SEEDED_COMPLETE","PROJECT EXECUTION SUCCESSFUL"]),records)

if __name__=="__main__":unittest.main()
