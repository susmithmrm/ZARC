# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from decimal import Decimal
import json
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from vss_mapping import catalog_digest
from vss_plant import produce

class PlantMapping(unittest.TestCase):
    def setUp(self):
        self.catalog=json.dumps({"Vehicle":{"children":{"Speed":{"type":"sensor","datatype":"float","unit":"km/h"}}}}).encode()
        self.sha=catalog_digest(self.catalog)
    def test_synthetic_trajectory(self):
        result=produce(self.catalog,self.sha,100)
        self.assertEqual(result,produce(self.catalog,self.sha,100))
        self.assertEqual(len(result["samples"]),100)
        for i,row in enumerate(result["samples"]):
            s=row["sample"]
            self.assertEqual(s["id"],"Vehicle.Speed")
            self.assertEqual(s["logical_ms"],10*(i+1))
            self.assertEqual(s["authority"],"synthetic-observation-only")
            self.assertLessEqual(abs(Decimal(row["quantization_error_m_s"])),Decimal("0.0005"))
        self.assertFalse(result["qualification_asserted"])
    def test_rest_and_bad_catalog(self):
        self.assertEqual(produce(self.catalog,self.sha,1,0)["samples"][0]["sample"]["value"],"0.0000")
        with self.assertRaises(ValueError):produce(self.catalog,"a"*64,1)
        with self.assertRaises(ValueError):produce(self.catalog,self.sha,0)
if __name__=="__main__":unittest.main()
