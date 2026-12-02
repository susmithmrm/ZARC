from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from change_impact import analyze

class Impact(unittest.TestCase):
    def setUp(self):
        self.z=[{"ID":"O","Parent":"MISSION","Verification_ID":"V0"},
                {"ID":"A","Parent":"O","Verification_ID":"V1"},
                {"ID":"B","Parent":"O","Verification_ID":"V2"},
                {"ID":"C","Parent":"MISSION","Verification_ID":"V3"}]
        self.m=[{"Requirement_ID":i,"Candidate_implementation_paths":p}
                for i,p in [("O",""),("A","src/a.c"),("B","src/b.c"),("C","")]]
        self.a=[{"Requirement_ID":r["ID"],"Design_documents":"docs/design.md"} for r in self.z]

    def test_linked_change(self):
        r=analyze(self.z,self.m,self.a,["src/a.c"])
        self.assertEqual(r["direct"],["A"])
        self.assertEqual(r["review_candidates"],["A","B","O"])
        self.assertEqual(r["unresolved"],["C"])
        self.assertFalse(r["mandatory_tests_waived"])
        self.assertFalse(r["accepted_evidence_reuse"])

    def test_unknown_path(self):
        r=analyze(self.z,self.m,self.a,["new/file.c"])
        self.assertEqual(r["unresolved"],["A","B","C","O"])
        self.assertEqual(r["gate"],"OPEN")

    def test_requirement_change(self):
        r=analyze(self.z,self.m,self.a,[],["O"])
        self.assertEqual(r["review_candidates"],["A","B","O"])

    def test_bad_inventory_or_path(self):
        for path in ("../src/a.c","/tmp/x","src//a.c"):
            with self.assertRaises(ValueError):
                analyze(self.z,self.m,self.a,[path])
        with self.assertRaises(ValueError):
            analyze(self.z,self.m[:-1],self.a,["src/a.c"])

if __name__=="__main__":
    unittest.main()
