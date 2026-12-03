# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from diagnostic_session import DiagnosticSession
from reference_lab import run
BINARY=Path(sys.argv.pop(1))

class Sessions(unittest.TestCase):
    def setUp(self):
        self.record=run(BINARY,"stale")
        descriptors=[{"id":"stale","fault_code":7,"diagnostic_code":"fixture-stale",
                      "debounce":1,"aging":1,"max_occurrences":10,"max_age_ms":20}]
        self.service=DiagnosticSession({"reader":["read-events"],"observer":["read-availability"],"excluded":[]},
            self.record,descriptors,{"reference":["stale"]},1,10)
    def test_session_boundaries(self):
        s=self.service
        self.assertEqual(s.open("reader",0)["status"],"UNAVAILABLE")
        s.availability(True,1)
        self.assertEqual(s.open("excluded",1)["status"],"REFUSED")
        self.assertEqual(s.open("unlisted",1)["status"],"REFUSED")
        a=s.open("reader",2)
        self.assertEqual(a["status"],"OPEN")
        self.assertEqual(s.open("reader",2)["status"],"ALREADY_OPEN")
        self.assertEqual(s.open("observer",2)["status"],"BUSY")
        self.assertEqual(s.request("observer",a["session"],"read-events",3)["status"],"NO_ACTIVE_SESSION")
        for op in ("clear-events","read-availability","raw-device"):
            self.assertEqual(s.request("reader",a["session"],op,3),{"status":"REFUSED","data":None})
        r=s.request("reader",a["session"],"read-events",12)
        self.assertEqual(r["status"],"RECORDED_DIAGNOSTIC_OBSERVATION")
        self.assertFalse(r["current_measurement"])
        self.assertEqual(r["source_commit"],self.record["source_commit"])
        self.assertEqual(r["data"]["stale"]["status"],"ACTIVE")
        r["data"]["stale"]["status"]="changed"
        self.assertEqual(s.request("reader",a["session"],"read-events",12)["data"]["stale"]["status"],"ACTIVE")
        self.assertEqual(s.request("reader",a["session"],"read-events",13)["status"],"NO_ACTIVE_SESSION")
        b=s.open("observer",13)
        self.assertNotEqual(a["session"],b["session"])
        self.assertEqual(s.request("observer",b["session"],"read-availability",13)["data"]["reference"],"INHIBITED")
        s.availability(False,14)
        self.assertEqual(s.request("observer",b["session"],"read-availability",14)["status"],"UNAVAILABLE")
        s.availability(True,15)
        self.assertEqual(s.request("observer",b["session"],"read-availability",15)["status"],"NO_ACTIVE_SESSION")
        c=s.open("observer",15)
        self.assertEqual(s.close("observer",c["session"],16),"CLOSED")
        with self.assertRaises(ValueError):s.open("reader",15)
    def test_no_automatic_freshness_or_qualification(self):
        s=self.service;s.availability(True,100)
        a=s.open("reader",100)
        r=s.request("reader",a["session"],"read-events",105)
        self.assertEqual(r["recorded_logical_ms"],40)
        self.assertFalse(r["qualification_asserted"])
        self.assertFalse(r["current_measurement"])
    def test_scoped_versioned_catalog(self):
        s=self.service
        self.assertEqual(s.describe("reader",1,1,0),{"status":"UNAVAILABLE","data":None})
        s.availability(True,1)
        reader=s.open("reader",1)["session"]
        self.assertEqual(s.describe("observer",reader,1,1),{"status":"NO_ACTIVE_SESSION","data":None})
        self.assertEqual(s.describe("reader",reader,2,1),{"status":"UNSUPPORTED_VERSION","data":None})
        first=s.describe("reader",reader,1,1)
        self.assertEqual(first["status"],"RECORDED_DIAGNOSTIC_CATALOG")
        self.assertTrue(first["data"]["read_only"])
        self.assertFalse(first["data"]["current_measurement"])
        self.assertEqual(first["data"]["schema"],1)
        expected={"read-events":{"response":"RECORDED_DIAGNOSTIC_OBSERVATION",
                                 "diagnostic_codes":{"stale":"fixture-stale"}}}
        self.assertEqual(first["data"]["operations"],expected)
        first["data"]["operations"]["read-events"]["diagnostic_codes"]["stale"]="changed"
        second=s.describe("reader",reader,1,1)
        self.assertEqual(second["data"]["operations"],expected)
        self.assertEqual(first["catalog_sha256"],second["catalog_sha256"])
        self.assertEqual(len(second["catalog_sha256"]),64)
        self.assertEqual(s.describe("reader",reader,1,12),{"status":"NO_ACTIVE_SESSION","data":None})
        observer=s.open("observer",12)["session"]
        report=s.describe("observer",observer,1,12)
        self.assertEqual(report["data"]["operations"],{
            "read-availability":{"response":"RECORDED_DIAGNOSTIC_OBSERVATION","function_ids":["reference"]}})
        self.assertNotEqual(report["catalog_sha256"],second["catalog_sha256"])
        s.availability(False,13)
        self.assertEqual(s.describe("observer",observer,1,13),{"status":"UNAVAILABLE","data":None})
if __name__=="__main__":unittest.main()
