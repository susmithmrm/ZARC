# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import copy
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from m03_closure_plan import audit, report_for, review_worklist


def fixture():
    def row(rid, mapping):
        return {"requirement": rid, "mapping": mapping, "owner_role": "fixture",
                "primary_component": "fixture", "verification_id": "T-" + rid,
                "acceptance_criterion": "fixture", "trace_status": "OPEN",
                "canonical_verdict": "NOT RUN"}
    reference = {"commit": "a" * 40, "input_sha256": {"baseline": "fixture"},
                 "records": [row("R1", "CANDIDATE_BOTH"), row("R2", "UNMAPPED"),
                             row("R3", "CANDIDATE_PARTIAL")]}
    current = copy.deepcopy(reference)
    current["commit"] = "b" * 40
    current["records"][1]["mapping"] = "CANDIDATE_BOTH"
    plan = {"schema": 1, "reference_commit": reference["commit"],
            "status": "CLOSURE_PLAN_NOT_ACCEPTED", "records": [
                {"id": rid, "workstream": "REPOSITORY_ENGINEERING",
                 "next_action": "fixture next action", "required_evidence": "fixture evidence"}
                for rid in ("R2", "R3")]}
    return plan, reference, current


class ClosurePlanTests(unittest.TestCase):
    def test_candidate_progress_without_acceptance(self):
        report = audit(*fixture())
        self.assertEqual(report["planned_mapping_gaps"], 2)
        self.assertEqual(report["remaining_mapping_gaps"], 1)
        self.assertEqual(report["candidate_mappings_added_since_reference"], 1)
        self.assertFalse(report["approval_asserted"])
        self.assertTrue(all(x["canonical_verdict"] == "NOT RUN" for x in report["records"]))

    def test_invalid_missing_duplicate_and_regression(self):
        for mutate in (
            lambda p,r,c: p["records"].pop(),
            lambda p,r,c: p["records"].append(copy.deepcopy(p["records"][0])),
            lambda p,r,c: p["records"][0].update(id="R1"),
            lambda p,r,c: p["records"][0].update(required_evidence=""),
            lambda p,r,c: p["records"][0].update(workstream="APPROVED"),
            lambda p,r,c: p.update(reference_commit="wrong"),
            lambda p,r,c: c["input_sha256"].update(baseline="changed"),
            lambda p,r,c: c["records"][0].update(mapping="UNMAPPED"),
        ):
            plan, ref, current = fixture()
            mutate(plan, ref, current)
            with self.assertRaises(ValueError):
                audit(plan, ref, current)


    def worklist_fixture(self):
        plan,reference,current=fixture()
        for row in current["records"]:
            row.update(candidate_code=["src/fixture.c"] if row["mapping"]!="UNMAPPED" else [],
                       candidate_tests=["tests/fixture.c"] if row["mapping"]=="CANDIDATE_BOTH" else [],
                       open_evidence="independent fixture review missing",
                       component_related_open_deviations=["D01"],
                       component_related_admission_gates=["A01"])
        current["admission_gates"]=[{"id":"A01","status":"OPEN"}]
        current["open_deviations"]=[{"id":"D01","disposition":"fixture review pending"}]
        architecture={"review_findings":[
            {"id":"RF01","status":"OPEN","severity":"HIGH","owner_role":"fixture",
             "finding":"fixture finding","required_disposition":"actual review required"},
            {"id":"RF02","status":"CORRECTED_IN_RECORD","severity":"LOW","owner_role":"fixture",
             "finding":"historical fixture correction","required_disposition":"record corrected"}]}
        return current, audit(plan,reference,current)["records"], architecture

    def test_worklist_includes_mapped_and_unmapped_without_acceptance(self):
        report=review_worklist(*self.worklist_fixture())
        self.assertEqual(report["requirements_pending_review"],3)
        self.assertEqual(report["requirement_states"],{"CANDIDATE_REVIEW_REQUIRED":2,
                                                       "MAPPING_AND_REVIEW_REQUIRED":1})
        self.assertEqual(report["open_review_findings"],1)
        self.assertEqual(len(report["review_findings"]),2)
        self.assertIsNone(report["requirements"][0]["historical_workstream"])
        self.assertEqual(report["requirements"][1]["historical_workstream"],"REPOSITORY_ENGINEERING")
        self.assertTrue(all(not r["acceptance_asserted"] and not r["independent_review_asserted"]
                            for r in report["requirements"]))
        self.assertFalse(report["approval_asserted"])

    def test_worklist_rejects_unexpected_or_unsupported_acceptance(self):
        for mutate in (
            lambda c,p,a:c["records"][0].update(trace_status="PASS"),
            lambda c,p,a:c["records"][0].update(canonical_verdict="PASS"),
            lambda c,p,a:c["records"][0].update(open_evidence=""),
            lambda c,p,a:a["review_findings"][0].update(status="ACCEPTED"),
            lambda c,p,a:a["review_findings"].append(copy.deepcopy(a["review_findings"][0])),
            lambda c,p,a:a["review_findings"].clear(),
        ):
            current,planned,architecture=self.worklist_fixture()
            mutate(current,planned,architecture)
            with self.assertRaises(ValueError):
                review_worklist(current,planned,architecture)

    def test_committed_plan_accounts_for_all_reference_gaps(self):
        result = report_for(ROOT, "HEAD")
        self.assertEqual(result["planned_mapping_gaps"], 99)
        self.assertEqual(len(result["records"]), 99)
        self.assertEqual(sum(result["workstreams"].values()), 99)
        self.assertEqual(sum(result["remaining_by_workstream"].values()), result["remaining_mapping_gaps"])
        worklist=result["review_worklist"]
        self.assertEqual(worklist["commit"],result["current_commit"])
        self.assertEqual(worklist["requirements_pending_review"],267)
        self.assertEqual(sum(worklist["requirement_states"].values()),267)
        self.assertEqual(len(worklist["admission_gates"]),7)
        self.assertEqual(len(worklist["review_findings"]),14)
        self.assertFalse(worklist["approval_asserted"])
        self.assertFalse(result["approval_asserted"])


if __name__ == "__main__":
    unittest.main()
