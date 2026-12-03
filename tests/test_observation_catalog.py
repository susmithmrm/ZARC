# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import copy
import json
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from observation_catalog import catalog,REFERENCE,METRICS
from reference_lab import run
BINARY=Path(sys.argv.pop(1))
class Catalog(unittest.TestCase):
    def setUp(self):self.data=json.loads(REFERENCE.read_text())
    def test_inventory(self):
        r=catalog(self.data);o=r["objects"]
        self.assertEqual(len(o),13)
        self.assertEqual(sum(v["kind"]=="component" for v in o.values()),3)
        self.assertEqual(sum(v["kind"]=="interface" for v in o.values()),4)
        self.assertEqual(sum(v["kind"]=="route" for v in o.values()),2)
        self.assertTrue(all(v["observation"] is None for v in o.values()))
        self.assertEqual(set(r["indicators"]),set(METRICS))
        self.assertTrue(all(v["status"]=="UNAVAILABLE" for v in r["indicators"].values()))
        data=copy.deepcopy(self.data);data["node"]["resources"]=["fixture-input"];data["instances"][0]["owns"]=["fixture-input"]
        self.assertEqual(catalog(data)["objects"]["resource:fixture-input"]["owner"],"source")
        data["instances"][1]["owns"]=["fixture-input"]
        with self.assertRaises(ValueError):catalog(data)
    def test_actual_reference(self):
        for scenario in ("nominal","invalid","stale","duplicate"):
            rec=run(BINARY,scenario)
            r=catalog(self.data,rec,20);o=r["objects"]
            selected=[v for v in o.values() if v["observation"] is not None]
            self.assertEqual(len(selected),2 if scenario=="nominal" else 0)
            if selected:
                self.assertEqual(o["interface:source:temperature"]["observation"]["value"],25000)
            self.assertEqual(r["record_provenance"]["binary_sha256"],rec["binary_sha256"])
            self.assertTrue(all(v["observation"] is None for v in catalog(self.data,rec,21)["objects"].values()))
            other=copy.deepcopy(self.data);other["node"]["memory_bytes"]+=1
            with self.assertRaises(ValueError):catalog(other,rec,0)
        self.assertFalse(r["qualification_asserted"])
if __name__=="__main__":unittest.main()
