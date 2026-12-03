# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from observation_intent import Intent,METHOD
from reference_lab import run
BINARY=Path(sys.argv.pop(1))

class IntentTests(unittest.TestCase):
    def setUp(self):
        self.nominal=run(BINARY,"nominal");self.invalid=run(BINARY,"invalid")
        self.i=Intent({"session-a":"reader-a","session-b":"reader-b"},self.nominal["source_commit"],self.nominal["binary_sha256"],10,1)
    def req(self,n=1,**kw):
        return dict({"session":"session-a","principal":"reader-a","method":METHOD,"request_id":n,"major":1,
                     "scenario":"nominal","valid_from_ms":0,"valid_until_ms":20},**kw)
    def test_refusal_and_acknowledgement(self):
        for req,status in ((self.req(major=2),"INCOMPATIBLE_VERSION"),(self.req(scenario="unknown"),"INVALID_VALUE"),
                           (self.req(method="raw-device"),"UNSUPPORTED_OPERATION"),
                           (self.req(valid_from_ms=5),"OUTSIDE_VALIDITY_WINDOW")):
            self.assertEqual(self.i.submit(req,0),status)
            self.assertIsNone(self.i.snapshot(0)["pending"])
        self.assertEqual(self.i.submit(self.req(),0),"ACKNOWLEDGED")
        self.assertIsNone(self.i.snapshot(0)["observed_view"])
        self.assertEqual(self.i.submit(self.req(),1),"ACKNOWLEDGED")
        self.assertEqual(self.i.submit(self.req(scenario="invalid"),1),"IDENTITY_CONFLICT")
        self.assertEqual(self.i.submit(self.req(2,session="session-b",principal="reader-b"),1),"BUSY")
        self.assertEqual(self.i.feedback("session-a","reader-a",1,self.invalid,2),"INCOMPATIBLE_FEEDBACK")
        self.assertIsNone(self.i.snapshot(2)["observed_view"])
        self.assertEqual(self.i.feedback("session-a","reader-a",1,self.nominal,3),"CONFIRMED_RECORDED_VIEW")
        self.assertEqual(self.i.submit(self.req(),3),"CONFIRMED_RECORDED_VIEW")
        self.assertEqual(self.i.snapshot(3)["observed_view"]["scenario"],"nominal")
    def test_timeout_cancel_and_eviction(self):
        self.assertEqual(self.i.submit(self.req(),0),"ACKNOWLEDGED")
        self.assertEqual(self.i.cancel("session-a","reader-a",1,1),"CANCELLATION_REQUESTED")
        self.assertIsNone(self.i.snapshot(1)["observed_view"])
        self.assertEqual(self.i.feedback("session-a","reader-a",1,self.nominal,2),"CONFIRMED_RECORDED_VIEW")
        previous=self.i.snapshot(2)["observed_view"]
        second=self.req(2,scenario="invalid",valid_until_ms=5)
        self.assertEqual(self.i.submit(second,3),"ACKNOWLEDGED")
        self.assertEqual(self.i.cancel("session-a","reader-a",2,4),"CANCELLATION_REQUESTED")
        self.assertEqual(self.i.submit(second,6),"OUTCOME_UNKNOWN")
        self.assertEqual(self.i.feedback("session-a","reader-a",2,self.invalid,6),"NO_PENDING_CONFIRMATION")
        self.assertEqual(self.i.snapshot(6)["observed_view"],previous)
        self.assertEqual(self.i.submit(self.req(),6),"OUTCOME_UNKNOWN")
        self.assertEqual(self.i.snapshot(17)["retained_outcomes"],0)
        self.assertEqual(self.i.submit(second,17),"OUTCOME_UNKNOWN")
        with self.assertRaises(ValueError):self.i.snapshot(16)
    def test_identity_validation(self):
        with self.assertRaises(ValueError):self.i.submit(self.req(principal="other"),0)
        with self.assertRaises(ValueError):self.i.submit(self.req(request_id=True),0)
        self.i.submit(self.req(),0)
        bad=dict(self.nominal,source_commit="a"*40)
        with self.assertRaises(ValueError):self.i.feedback("session-a","reader-a",1,bad,1)
        self.assertIsNone(self.i.snapshot(1)["observed_view"])
if __name__=="__main__":unittest.main()
