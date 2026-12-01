# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import copy
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from m03_closure_plan import audit, report_for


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

    def test_committed_plan_accounts_for_all_reference_gaps(self):
        result = report_for(ROOT, "HEAD")
        self.assertEqual(result["planned_mapping_gaps"], 99)
        self.assertEqual(len(result["records"]), 99)
        self.assertEqual(sum(result["workstreams"].values()), 99)
        self.assertEqual(sum(result["remaining_by_workstream"].values()), result["remaining_mapping_gaps"])
        self.assertFalse(result["approval_asserted"])


if __name__ == "__main__":
    unittest.main()
