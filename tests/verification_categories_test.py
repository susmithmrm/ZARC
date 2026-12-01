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
from verification_categories import export_requirement_links, audit_requirement_exchange
from verify_evidence import BASELINE_FIELDS, TRACE_FIELDS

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


class RequirementExchangeTests(unittest.TestCase):
    def snapshots(self):
        def raw(fields, rows):
            output = io.StringIO(newline="")
            writer = csv.writer(output)
            writer.writerow(fields)
            writer.writerows(rows)
            return output.getvalue().encode("utf-8")
        base = raw(BASELINE_FIELDS, [
            ["R1", "OBJ", "ALL", "fixture", "Z1", "T-R1", "Test",
             "fixture", "G1", "owner", "BASELINED", "NOT RUN"],
            ["R2", "OBJ", "ALL", "fixture 2", "Z2", "T-R2", "Review",
             "fixture", "G1", "owner", "BASELINED", "NOT RUN"]])
        trace = raw(TRACE_FIELDS, [
            ["R1", "Z1", "T-R1", "Test", "fixture", "src/a.c",
             "tests/a.c", "OPEN", "external review pending"],
            ["R2", "Z2", "T-R2", "Review", "fixture", "", "",
             "PARTIAL_OPEN", "external review pending"]])
        return base, trace

    def test_round_trip_preserves_links_and_verdicts(self):
        base, trace = self.snapshots()
        record = export_requirement_links(base, trace, COMMIT)
        self.assertEqual(record["baseline_sha256"], hashlib.sha256(base).hexdigest())
        self.assertEqual(record["records"][0]["candidate_tests"], "tests/a.c")
        self.assertEqual(record["records"][1]["trace_status"], "PARTIAL_OPEN")
        self.assertIn("Open_evidence", record["omitted_fields"]["trace"])
        returned = json.loads(json.dumps(record))
        returned["records"].reverse()
        result = audit_requirement_exchange(base, trace, COMMIT, returned)
        self.assertTrue(result["complete_profile_round_trip"])
        self.assertFalse(result["approval_asserted"])
        self.assertFalse(result["canonical_write_performed"])

    def test_reports_unsupported_fields(self):
        base, trace = self.snapshots()
        returned = export_requirement_links(base, trace, COMMIT)
        returned["extension"] = "fixture"
        returned["records"][0]["custom"] = "fixture"
        result = audit_requirement_exchange(base, trace, COMMIT, returned)
        self.assertEqual(result["unsupported_fields"], ["R1:custom", "envelope:extension"])
        self.assertFalse(result["complete_profile_round_trip"])

    def test_rejects_loss_changed_verdicts_and_duplicate_ids(self):
        base, trace = self.snapshots()
        for mutate in (
            lambda p: p.update(schema=True),
            lambda p: p.update(revision="b"*40),
            lambda p: p["records"].pop(),
            lambda p: p["records"][0].update(verification="wrong"),
            lambda p: p["records"][0].update(canonical_verdict="PASS"),
            lambda p: p["records"][1].update(id="R1"),
            lambda p: p["records"][0].pop("candidate_tests"),
            lambda p: p["omitted_fields"]["trace"].clear(),
        ):
            returned = export_requirement_links(base, trace, COMMIT)
            mutate(returned)
            with self.assertRaises(ValueError):
                audit_requirement_exchange(base, trace, COMMIT, returned)
        with self.assertRaises(ValueError):
            export_requirement_links(base, trace.replace(b"T-R1", b"wrong"), COMMIT)


if __name__ == "__main__":
    unittest.main()
