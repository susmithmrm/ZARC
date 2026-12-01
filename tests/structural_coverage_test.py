# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from structural_coverage import audit, audit_files, digest

BUILD = b"synthetic executable"
EXECUTION_SHA = "b" * 64


def fixture():
    identity = {"schema": 1, "commit": "a" * 40, "configuration": "fixture",
                "build_sha256": digest(BUILD)}
    plan = dict(identity, scope_ref="candidate scope", required=[
        {"unit": "unit.c", "metric": "branch", "minimum_basis_points": 8000, "test_ids": ["T1"]}])
    execution = dict(identity, tests=[{"id": "T1", "status": "PASS"}])
    coverage = dict(identity, execution_sha256=EXECUTION_SHA, measurements=[
        {"unit": "unit.c", "metric": "branch", "covered": 8, "total": 10,
         "test_ids": ["T1"], "exclusions": []}])
    return plan, execution, coverage


class StructuralCoverageTests(unittest.TestCase):
    def test_exact_threshold_not_approval(self):
        result = audit(*fixture(), BUILD, EXECUTION_SHA)
        self.assertTrue(result["within_declared_scope"])
        self.assertFalse(result["approval_asserted"])
        self.assertEqual(result["records"][0]["coverage_basis_points_floor"], 8000)

    def test_missing_deficit_exclusion_and_unexecuted_test(self):
        for mutate in (
            lambda p,e,c: c.update(measurements=[]),
            lambda p,e,c: c["measurements"][0].update(covered=7),
            lambda p,e,c: c["measurements"][0].update(exclusions=[
                {"id": "x", "rationale": "fixture", "review_ref": "unverified"}]),
            lambda p,e,c: e["tests"][0].update(status="SKIPPED"),
            lambda p,e,c: c["measurements"][0].update(test_ids=["other"]),
        ):
            plan, execution, coverage = fixture()
            mutate(plan, execution, coverage)
            self.assertFalse(audit(plan, execution, coverage, BUILD, EXECUTION_SHA)
                             ["within_declared_scope"])

    def test_no_rounding_up(self):
        plan, execution, coverage = fixture()
        coverage["measurements"][0].update(covered=79999, total=100000)
        result = audit(plan, execution, coverage, BUILD, EXECUTION_SHA)
        self.assertFalse(result["within_declared_scope"])
        self.assertEqual(result["records"][0]["coverage_basis_points_floor"], 7999)

    def test_reject_inconsistent_and_malformed_records(self):
        for mutate in (
            lambda p,e,c: p.update(schema=True),
            lambda p,e,c: p.update(required=[]),
            lambda p,e,c: e.update(configuration="other"),
            lambda p,e,c: c.update(execution_sha256="wrong"),
            lambda p,e,c: c.update(build_sha256="wrong"),
            lambda p,e,c: c["measurements"][0].update(total=0),
            lambda p,e,c: c["measurements"][0].update(covered=True),
            lambda p,e,c: c["measurements"][0].update(covered=11),
            lambda p,e,c: c["measurements"].append(copy.deepcopy(c["measurements"][0])),
            lambda p,e,c: p["required"][0].update(minimum_basis_points=0),
            lambda p,e,c: e["tests"].append(copy.deepcopy(e["tests"][0])),
            lambda p,e,c: c["measurements"][0].update(metric="mcdc"),
        ):
            plan, execution, coverage = fixture()
            mutate(plan, execution, coverage)
            with self.assertRaises(ValueError):
                audit(plan, execution, coverage, BUILD, EXECUTION_SHA)

    def test_snapshot_identity(self):
        plan, execution, coverage = fixture()
        raw_execution = json.dumps(execution).encode()
        coverage["execution_sha256"] = digest(raw_execution)
        with tempfile.TemporaryDirectory() as directory:
            paths = [Path(directory) / n for n in ("plan", "execution", "coverage", "build")]
            for path, raw in zip(paths, (json.dumps(plan).encode(), raw_execution,
                                         json.dumps(coverage).encode(), BUILD)):
                path.write_bytes(raw)
            self.assertTrue(audit_files(*paths)["within_declared_scope"])
            paths[1].write_bytes(raw_execution + b" ")
            with self.assertRaisesRegex(ValueError, "test snapshot mismatch"):
                audit_files(*paths)
            paths[1].write_bytes(raw_execution)
            paths[3].write_bytes(BUILD + b"changed")
            with self.assertRaisesRegex(ValueError, "build/configuration/revision mismatch"):
                audit_files(*paths)


if __name__ == "__main__":
    unittest.main()
