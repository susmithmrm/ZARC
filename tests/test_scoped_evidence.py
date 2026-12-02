# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from scoped_evidence import canonical,sha,manifest,verify,recipient_record
from physical_correlation import compare
class Evidence(unittest.TestCase):
    def test_exchange(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);payload=b"synthetic evidence";(root/"record.json").write_bytes(payload)
            e={"name":"record.json","status":"AVAILABLE","bytes":len(payload),"sha256":sha(payload)}
            m=manifest("supplier","a"*40,"bench","method-v1",["synthetic only"],[e])
            raw=canonical(m);r=verify(raw,sha(raw),root,"bench")
            decision=recipient_record(r,"recipient","ACCEPT","scope only","role-1")
            for invalid in (dict(r,entries=[]),dict(r,schema=True),dict(r,origin_authenticated=True),
                            dict(r,entries=r["entries"]*2)):
                with self.assertRaises(ValueError):recipient_record(invalid,"recipient","ACCEPT","invalid","role-1")
            malformed=canonical(dict(m,schema=True))
            with self.assertRaises(ValueError):verify(malformed,sha(malformed),root,"bench")
            self.assertFalse(decision["authority_verified"]);self.assertEqual(m["source_decision"],"none")
            for bad in ("other",):
                with self.assertRaises(ValueError):verify(raw,sha(raw),root,bad)
            (root/"record.json").write_bytes(b"changed")
            with self.assertRaises(ValueError):verify(raw,sha(raw),root,"bench")
            m=manifest("supplier","a"*40,"bench","method-v1",["synthetic"],[{"name":"private","status":"WITHHELD","bytes":None,"sha256":None}])
            raw=canonical(m);r=verify(raw,sha(raw),root,"bench")
            with self.assertRaises(ValueError):recipient_record(r,"recipient","ACCEPT","missing","role-1")
            self.assertEqual(recipient_record(r,"recipient","DEFER","missing","role-1")["declared_decision"],"DEFER")
    def test_correlation(self):
        p={"schema":1,"condition_id":"synthetic","unit":"mC","tolerance":"10","uncertainty":"2","fixture_id":"fixture","instrument_id":"mock","stimulus_id":"s"}
        def row(t,v):return {"logical_ms":t,"value":v,"stimulus_id":"s","unit":"mC"}
        r=compare(p,[row(0,"100"),row(1,"100"),row(2,"100")],[row(0,"108"),row(1,"111"),row(2,"113")])
        self.assertEqual([x["status"] for x in r["rows"]],["WITHIN_GUARD_BAND","INDETERMINATE","OUTSIDE_TOLERANCE"])
        self.assertFalse(r["all_within"])
        with self.assertRaises(ValueError):compare(p,[row(0,"100")],[row(1,"100")])
        with self.assertRaises(ValueError):compare(dict(p,schema=True),[row(0,"100")],[row(0,"100")])
if __name__=="__main__":unittest.main()
