# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from release_review_inputs import review_readiness,dependency_transition
class Review(unittest.TestCase):
    def test_readiness(self):
        c={"id":"change","revision":"a"*40,"scope":"bench","author":"author","origin":"AI_ASSISTED","required_tests":["T-1"]}
        e={"test":"T-1","revision":"a"*40,"scope":"bench","status":"NOT_RUN","artifact_sha256":None}
        r={"identity":"reviewer","kind":"HUMAN","authority_ref":"role-1","scope":"bench","conflicts":False}
        self.assertEqual(review_readiness(c,[e],r)["status"],"INCOMPLETE")
        with self.assertRaises(ValueError):review_readiness(c,[dict(e,artifact_sha256="b"*64)],r)
        e=dict(e,status="PASS",artifact_sha256="b"*64)
        self.assertEqual(review_readiness(c,[e],dict(r,kind="AUTOMATED"))["status"],"INCOMPLETE")
        self.assertEqual(review_readiness(c,[e],dict(r,identity="author"))["status"],"INCOMPLETE")
        result=review_readiness(c,[e],r)
        self.assertEqual(result["status"],"READY_FOR_INDEPENDENT_REVIEW")
        self.assertEqual(result["acceptance"],"OPEN")
        self.assertFalse(result["authority_verified"])
        self.assertEqual(review_readiness(dict(c,origin="HUMAN"),[e],r)["acceptance"],"OPEN")
    def test_transition(self):
        inputs=[{"id":"provider","version":"1.0.0","sha256":"a"*64,"owner":"owner","availability":"END_OF_SUPPORT","license_disposition":"REVIEW_REQUIRED"},
                {"id":"other","version":"1.0.0","sha256":"b"*64,"owner":"owner","availability":"UNKNOWN","license_disposition":"RESTRICTED"}]
        configs=[{"id":"affected","inputs":["provider"],"verification_ids":["T-1","T-2"],"maintenance_owner":"owner"},
                 {"id":"not-affected","inputs":["other"],"verification_ids":["T-3"],"maintenance_owner":"owner"}]
        a=[{"id":"candidate","version":"2.0.0","feasibility":"OPEN","owner":"owner"}]
        result=dependency_transition(inputs,configs,"provider",a)
        self.assertEqual([x["configuration"] for x in result["affected"]],["affected"])
        self.assertEqual(result["affected"][0]["required_reverification"],["T-1","T-2"])
        self.assertEqual(result["acceptance"],"OPEN")
        with self.assertRaises(ValueError):dependency_transition(inputs,configs,"missing",a)
        with self.assertRaises(ValueError):dependency_transition(inputs,configs,"provider",[dict(a[0],feasibility="ACCEPTED")])
if __name__=="__main__":unittest.main()
