# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import json
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from renode_reference import compare
from reference_lab import run
from lab_recording import SCENARIOS
BINARY=Path(sys.argv.pop(1))
class RenodeLog(unittest.TestCase):
    def test_comparison(self):
        records={s:run(BINARY,s) for s in SCENARIOS}
        lines=["ZARC_FRAME "+s+" "+json.dumps(f) for s in SCENARIOS for f in records[s]["frames"]]
        raw="\n".join(lines+["ZARC_REPLAY_COMPLETE","PROJECT EXECUTION SUCCESSFUL"])
        self.assertEqual(set(compare(raw,records)),set(SCENARIOS))
        for bad in (raw.replace("PROJECT EXECUTION SUCCESSFUL",""),raw.replace("ZARC_REPLAY_COMPLETE",""),"\n".join(raw.splitlines()[1:])):
            with self.assertRaises(ValueError):compare(bad,records)
if __name__=="__main__":unittest.main()
