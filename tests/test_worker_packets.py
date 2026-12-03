# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from worker_packets import MANIFEST,PATHS,baseline_rows,validate_packets,packet
from lab_recording import loads
class Packets(unittest.TestCase):
    def test_exact_frozen_partition(self):
        m=loads(MANIFEST.read_text(encoding="utf-8"))
        rows=[baseline_rows(m["baseline_commit"],p) for p in PATHS]
        validate_packets(m,*rows)
        output=[packet(m,*rows,l["lane"]) for l in m["lanes"]]
        ids=[r["canonical"]["ID"] for p in output for r in p["requirements"]]
        self.assertEqual(len(ids),207);self.assertEqual(len(set(ids)),207)
        self.assertTrue(all(r["canonical"]["Acceptance"] for p in output for r in p["requirements"]))
        self.assertTrue(all(p["agents_dispatched"]==0 for p in output))
        for mutate in (lambda x:x["lanes"][0]["requirement_ids"].pop(),
                       lambda x:x["lanes"][0]["requirement_ids"].append(x["lanes"][1]["requirement_ids"][0]),
                       lambda x:x.update(agents_dispatched=30),
                       lambda x:x["lanes"][0].update(assignment="RUNNING")):
            bad=copy.deepcopy(m);mutate(bad)
            with self.assertRaises(ValueError):validate_packets(bad,*rows)
if __name__=="__main__":unittest.main()
