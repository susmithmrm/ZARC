# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import copy
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from applicability_candidate import evaluate,rows,DIR,PROFILES

def manifest(profile):
    return {"schema":1,"profile":profile,"provider":"native-zephyr",
            "capabilities":["COMPONENTS","VIRTUAL_ECU"],"links":[],"external_ai":False,"owner":"platform-review"}

class Applicability(unittest.TestCase):
    def setUp(self):
        self.req=rows(DIR/"Z12.csv");self.scopes=rows(DIR/"SCOPE-DICTIONARY.csv")
    def evaluate(self,m):return evaluate(self.req,self.scopes,m)
    def test_all_profiles(self):
        for profile in PROFILES:
            m=manifest(profile)
            if profile in ("companion","integrated"):
                m["links"]=["UART" if profile=="companion" else "IPC"]
                m["capabilities"].append("TRANSPORT")
            r=self.evaluate(m)
            self.assertEqual(len(r["requirements"]),len(self.req))
            self.assertEqual(sum(r["counts"].values()),len(self.req))
            self.assertEqual(r["admission"],"BLOCKED_PENDING_INDEPENDENT_REVIEW")
            self.assertFalse(r["qualification_asserted"])
            self.assertFalse(r["dependency_gaps"])
            self.assertEqual(r["derived_capabilities"]["ZONE"],profile=="zonal")
            self.assertTrue(all(x["status"]=="SEPARATE_SCOPE_REVIEW" for x in r["requirements"] if x["allocation_scope"]=="PORTFOLIO"))
            self.assertTrue(all(x["status"]!="NOT_APPLICABLE" and x["independent_review"]=="OPEN" for x in r["requirements"]))
    def test_ai_and_dependency(self):
        m=manifest("standalone");self.assertFalse(self.evaluate(m)["derived_capabilities"]["AI"])
        m["external_ai"]=True;self.assertTrue(self.evaluate(m)["derived_capabilities"]["AI"])
        m["external_ai"]=False;m["capabilities"].append("EDGE_AI")
        self.assertTrue(self.evaluate(m)["derived_capabilities"]["EDGE_AI_OR_EXTERNAL_AI"])
        m["capabilities"].append("CAN_DIAGNOSTICS")
        self.assertIn("CAN_DIAGNOSTICS requires CAN",self.evaluate(m)["dependency_gaps"])
        m["capabilities"].extend(["CAN","TRANSPORT","AUTOMOTIVE_DIAGNOSTICS","DIAGNOSTICS"])
        self.assertFalse(self.evaluate(m)["dependency_gaps"])
        for bad in ("AI","ZONE","EDGE_AI_OR_EXTERNAL_AI","unknown","ZARC-VER-023"):
            n=copy.deepcopy(m);n["capabilities"].append(bad)
            with self.assertRaises(ValueError):self.evaluate(n)
    def test_unknown_predicate(self):
        req=copy.deepcopy(self.req);req[0]["Scope"]="UNKNOWN"
        r=evaluate(req,self.scopes,manifest("standalone"))
        self.assertEqual(r["requirements"][0]["status"],"UNRESOLVED")
        self.assertIn("Unknown requirement scope: UNKNOWN",r["dependency_gaps"])

if __name__=="__main__":unittest.main()
