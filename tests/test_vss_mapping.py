# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import json
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from vss_mapping import *

class Mapping(unittest.TestCase):
    def setUp(self):
        self.raw=json.dumps({"Vehicle":{"children":{"Speed":{"type":"sensor","datatype":"float","unit":"km/h"}}}}).encode()
        self.sha=catalog_digest(self.raw)
        self.sample={"id":BENCH,"unit":"mm/s","value":10000,"quality":"VALID","logical_ms":10,
                     "authority":"synthetic-observation-only","schema_version":"1"}
    def test_roundtrip(self):
        for value in (0,1,10000,100000):
            s=dict(self.sample,value=value)
            result=forward(s,self.raw,self.sha)
            self.assertEqual(reverse(result,self.raw,self.sha),s)
        self.assertEqual(forward(self.sample,self.raw,self.sha)["value"],"36.0000")
    def test_quality(self):
        for quality in ("INVALID","UNAVAILABLE"):
            s=dict(self.sample,value=None,quality=quality)
            self.assertEqual(reverse(forward(s,self.raw,self.sha),self.raw,self.sha),s)
    def test_refusals(self):
        for change in ({"id":"temperature_mc"},{"value":100001},{"value":True},{"unit":"m/s"},{"quality":"INVALID"},
                       {"authority":"actuator"},{"schema_version":"2"}):
            with self.assertRaises(ValueError): forward(dict(self.sample,**change),self.raw,self.sha)
        x=forward(self.sample,self.raw,self.sha)
        for change in ({"value":"0.0001"},{"schema_version":"5.0"},{"unit":"m/s"}):
            with self.assertRaises(ValueError): reverse(dict(x,**change),self.raw,self.sha)
        with self.assertRaises(ValueError): forward(self.sample,self.raw,"a"*64)
        raw=self.raw.replace(b"km/h",b"m/s")
        with self.assertRaises(ValueError): forward(self.sample,raw,catalog_digest(raw))
if __name__=="__main__": unittest.main()
