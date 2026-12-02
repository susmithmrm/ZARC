# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import copy
import json
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from component_exchange import metadata_view,conformance,ecosystem_record
from scoped_evidence import canonical,sha
FIXTURE=Path(__file__).resolve().parents[1]/"lab/exchange/composition-v2.json"
class Exchange(unittest.TestCase):
    def test_metadata(self):
        p={"id":"module","version":"1.0.0","owner":"supplier-a","sha256":"a"*64,
           "public_metadata":{"profile":"composition-v2-local","description":"synthetic"},"private_payload":"private"}
        g={"owner":"supplier-a","recipient":"supplier-b","package":"module","version":"1.0.0",
           "scope":"METADATA_ONLY","authority_ref":"declared-1"}
        self.assertEqual(metadata_view(p,"supplier-c",[g])["status"],"DENIED")
        r=metadata_view(p,"supplier-b",[g]);self.assertEqual(r["status"],"DECLARED_METADATA_VIEW")
        self.assertNotIn("private",str(r));self.assertFalse(r["authority_verified"])
        with self.assertRaises(ValueError):metadata_view(p,"supplier-b",[g,g])
    def test_conformance_and_record(self):
        data=json.loads(FIXTURE.read_text())
        r=conformance(data,sha(canonical(data)),"sample","1.0.0")
        self.assertEqual(r["status"],"COMPATIBLE_WITH_FIXTURE")
        bad=copy.deepcopy(data);bad["node"]["memory_bytes"]=1
        f=conformance(bad,sha(canonical(bad)),"sample","1.0.0")
        self.assertEqual(f["status"],"INCOMPATIBLE_WITH_FIXTURE")
        for disposition,report in (("FIXTURE_COMPATIBLE",r),("FIXTURE_INCOMPATIBLE",f),("WITHDRAWN",None),("UNREVIEWED",None)):
            e=ecosystem_record("sample","1.0.0","composition-v2-local",disposition,report)
            self.assertFalse(e["endorsement"]);self.assertFalse(e["qualification_asserted"])
        with self.assertRaises(ValueError):ecosystem_record("sample","1.0.0","composition-v2-local","FIXTURE_COMPATIBLE",f)
        with self.assertRaises(ValueError):conformance(data,"0"*64,"sample","1.0.0")
        with self.assertRaises(ValueError):conformance(data,sha(canonical(data)),"other","1.0.0")
        with self.assertRaises(ValueError):ecosystem_record("sample","2.0.0","composition-v2-local","FIXTURE_COMPATIBLE",r)
if __name__=="__main__":unittest.main()
