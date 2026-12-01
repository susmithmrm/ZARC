# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import copy
import csv
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from verification_categories import audit, audit_files, index_baseline, CATEGORIES
from verify_evidence import BASELINE_FIELDS

COMMIT = "a" * 40
CONFIG = "fixture"
BASE = {"R1": {"Verification_ID": "T-R1", "Acceptance": "fixture",
               "Evidence": "NOT RUN"}}


def fixture():
    return {"schema": 1, "commit": COMMIT, "configuration": CONFIG,
            "requirements": [{"id": "R1", "verification": "T-R1",
                              "scope": "CANDIDATE_SOFTWARE",
                              "scope_rationale": "synthetic software",
                              "scope_review_ref": "",
                              "categories": {k: {"status": "CANDIDATE_TEST",
                                                 "test_id": "test-" + k,
                                                 "procedure": "synthetic procedure",
                                                 "expected": "synthetic expected"}
                                             for k in CATEGORIES}}]}


class CategoryAuditTests(unittest.TestCase):
    def test_complete_candidate_is_not_accepted(self):
        report = audit(BASE, fixture(), COMMIT, CONFIG)
        self.assertTrue(report["candidate_categories_complete"])
        self.assertFalse(report["approval_asserted"])
        self.assertEqual(report["records"][0]["canonical_verdict"], "NOT RUN")

    def test_missing_and_proposed_exclusions_remain_open(self):
        for category in CATEGORIES:
            plan = fixture()
            del plan["requirements"][0]["categories"][category]
            result = audit(BASE, plan, COMMIT, CONFIG)
            self.assertFalse(result["candidate_categories_complete"])
            self.assertIn("R1: missing " + category, result["open_findings"])
        plan = fixture()
        plan["requirements"][0]["categories"]["negative"] = {
            "status": "EXCLUSION_PROPOSED", "rationale": "fixture", "review_ref": "unverified"}
        self.assertFalse(audit(BASE, plan, COMMIT, CONFIG)["candidate_categories_complete"])
        plan["requirements"] = []
        self.assertFalse(audit(BASE, plan, COMMIT, CONFIG)["candidate_categories_complete"])
        row = fixture()["requirements"][0]
        row.update(scope="EXTERNAL_OR_UNRESOLVED", categories={})
        self.assertFalse(audit(BASE, dict(plan, requirements=[row]), COMMIT, CONFIG)
                         ["candidate_categories_complete"])

    def test_reject_ambiguous_or_mismatched_records(self):
        for mutate in (
            lambda p: p.update(schema=True),
            lambda p: p.update(commit="b" * 40),
            lambda p: p.update(configuration="other"),
            lambda p: p["requirements"][0].update(verification="wrong"),
            lambda p: p["requirements"][0].update(id="unknown"),
            lambda p: p["requirements"][0]["categories"].update(other={}),
            lambda p: p["requirements"][0]["categories"]["positive"].update(expected=""),
            lambda p: p["requirements"][0]["categories"]["positive"].update(status="PASS"),
            lambda p: p["requirements"][0].update(scope="EXTERNAL_OR_UNRESOLVED"),
        ):
            plan = fixture()
            mutate(plan)
            with self.assertRaises(ValueError):
                audit(BASE, plan, COMMIT, CONFIG)
        plan = fixture()
        plan["requirements"].append(copy.deepcopy(plan["requirements"][0]))
        with self.assertRaises(ValueError):
            audit(BASE, plan, COMMIT, CONFIG)

    def test_file_snapshots_are_hashed(self):
        output = io.StringIO(newline="")
        writer = csv.DictWriter(output, fieldnames=BASELINE_FIELDS)
        writer.writeheader()
        writer.writerow(dict(zip(BASELINE_FIELDS, ["R1", "OBJ", "ALL", "fixture", "Z1",
            "T-R1", "Test", "fixture", "G1", "owner", "BASELINED", "NOT RUN"])))
        raw = output.getvalue().encode()
        with tempfile.TemporaryDirectory() as directory:
            baseline, plan = Path(directory) / "baseline.csv", Path(directory) / "plan.json"
            baseline.write_bytes(raw)
            plan.write_text(json.dumps(fixture()), encoding="utf-8")
            report = audit_files(baseline, plan, COMMIT, CONFIG)
            self.assertEqual(report["baseline_sha256"], hashlib.sha256(raw).hexdigest())
            self.assertEqual(report["plan_sha256"], hashlib.sha256(plan.read_bytes()).hexdigest())
            with self.assertRaises(ValueError):
                index_baseline(raw + raw.splitlines(keepends=True)[1])


if __name__ == "__main__":
    unittest.main()
