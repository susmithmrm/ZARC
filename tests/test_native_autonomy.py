# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from native_autonomy import verify
from reference_lab import run
BINARY=Path(sys.argv.pop(1))

class Autonomy(unittest.TestCase):
    def test_strict_oracle_and_loss(self):
        ref=run(BINARY,"nominal")["frames"]
        lines=[]
        for p in range(4):
            for i,f in enumerate(ref):
                lines.append(f'ZARC_AUTONOMY_FRAME {p} {p*5+i} {p+1} {f["temperature_mc"]} {f["simulated_demand_permille"]} {f["fault"]}')
            lines.append(f"ZARC_AUTONOMY_PHASE {p} "+("1 5 0 5 0" if p%2 else "0 2 3 0 2"))
        raw="\n".join(lines+["ZARC_AUTONOMY_COMPLETE","PROJECT EXECUTION SUCCESSFUL"])
        self.assertEqual(len(verify(raw,ref)["frames"]),20)
        for bad in (raw.replace("0 2 3 0 2","0 2 2 0 2",1),raw.replace("PROJECT EXECUTION SUCCESSFUL",""),
                    raw.replace("ZARC_AUTONOMY_COMPLETE",""),"\n".join(raw.splitlines()[1:])):
            with self.assertRaises(ValueError):verify(bad,ref)
if __name__=="__main__":unittest.main()
