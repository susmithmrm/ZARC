# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import copy
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from workstream_inventory import plan,read,ROOT
class Inventory(unittest.TestCase):
    def test_partition(self):
        r=read(ROOT/"docs/requirements-v2/Z12.csv");m=read(ROOT/"requirements/CURRENT-IMPLEMENTATION.csv");p=read(ROOT/"requirements/WORK-PACKAGES.csv")
        result=plan(r,m,p)
        self.assertEqual(result,plan(r,m,p))
        self.assertEqual(len(result["lanes"]),30)
        self.assertEqual(result["agents_dispatched"],0)
        ids=[q["id"] for l in result["lanes"] for q in l["requirements"]]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertEqual(set(ids),{q["ID"] for q in r})
        self.assertTrue(all(q["evidence"]=="NOT RUN" for l in result["lanes"] for q in l["requirements"]))
        self.assertFalse(result["qualification_asserted"])
        for n in (0,15,len(r)+1):
            with self.assertRaises(ValueError):plan(r,m,p,n)
        bad=copy.deepcopy(m);bad[0]["Evidence"]="PASS"
        with self.assertRaises(ValueError):plan(r,bad,p)
        with self.assertRaises(ValueError):plan(r,m[:-1],p)
if __name__=="__main__":unittest.main()
