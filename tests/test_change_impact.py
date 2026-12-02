from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from change_impact import analyze, evaluate_reference_cases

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

    def reference_case(self):
        return {"id":"known-impact","paths":["src/a.c"],"changed_requirements":[],
                "affected_checks":["V1","V3"],"unaffected_checks":["V2"],
                "unknown_checks":["V0"]}

    def test_reference_evaluation_reports_misses_and_uncertainty(self):
        result=evaluate_reference_cases(self.z,self.m,self.a,[self.reference_case()])
        case=result["cases"][0]
        self.assertEqual(case["missed_affected_checks"],["V3"])
        self.assertEqual(case["unnecessary_selected_checks"],["V2"])
        self.assertEqual(case["selected_unknown_checks"],["V0"])
        self.assertEqual(case["triage_unresolved_checks"],["V3"])
        self.assertEqual(case["missed_affected_not_flagged_unresolved"],[])
        self.assertEqual(result["missed_affected_total"],1)
        self.assertEqual(result["unnecessary_selected_total"],1)
        self.assertEqual(result["reference_unknown_total"],1)
        self.assertFalse(result["mandatory_tests_waived"])
        self.assertFalse(result["accepted_evidence_reuse"])
        self.assertEqual(result["independent_reference_approval"],"OPEN")

    def test_reference_evaluation_refuses_incomplete_or_conflicting_labels(self):
        for affected,unaffected,unknown in [
            (["V1"],["V2"],["V0"]),
            (["V1","V3"],["V2","V3"],["V0"]),
            (["V1","V3"],["V2"],["V9"]),
            (["V1","V1","V3"],["V2"],["V0"])]:
            case=self.reference_case()
            case.update(affected_checks=affected,unaffected_checks=unaffected,
                        unknown_checks=unknown)
            with self.assertRaises(ValueError):
                evaluate_reference_cases(self.z,self.m,self.a,[case])
        with self.assertRaises(ValueError):
            evaluate_reference_cases(self.z,self.m,self.a,
                                     [self.reference_case(),self.reference_case()])

    def test_perfect_reference_does_not_authorize_selection(self):
        case=self.reference_case()
        case.update(affected_checks=["V0","V1","V2"],unaffected_checks=["V3"],
                    unknown_checks=[])
        result=evaluate_reference_cases(self.z,self.m,self.a,[case])
        self.assertEqual(result["missed_affected_total"],0)
        self.assertEqual(result["unnecessary_selected_total"],0)
        self.assertEqual(result["gate"],"OPEN")
        self.assertFalse(result["mandatory_tests_waived"])

if __name__=="__main__":
    unittest.main()
