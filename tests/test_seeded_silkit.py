# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import json
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from silkit_coordinated import compare,PREFIX
from seeded_reference import run
from seeded_native import SEEDS
from lab_recording import SCENARIOS
BINARY=Path(sys.argv.pop(1))

class Seeded(unittest.TestCase):
    def test_seeded_oracle(self):
        for seed in SEEDS:
            for scenario in SCENARIOS:
                expected=run(BINARY,seed,scenario)
                lines=[PREFIX+json.dumps(dict(f,silkit_virtual_ms=(i+1)*10)) for i,f in enumerate(expected["frames"])]
                raw="\n".join(lines+["ZARC_SYNC_COMPLETE ecu"])
                self.assertEqual(compare(raw,expected)["frames"],expected["frames"])
                for bad in (raw.replace("ZARC_SYNC_COMPLETE ecu",""),"\n".join(raw.splitlines()[1:]),raw.replace('"silkit_virtual_ms": 10','"silkit_virtual_ms": 0',1)):
                    with self.assertRaises(ValueError):compare(bad,expected)
if __name__=="__main__":unittest.main()
