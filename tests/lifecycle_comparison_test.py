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
from lifecycle_comparison import audit, audit_files, COSTS, digest


def quantity(value):
    return {"value": value, "lower": value, "upper": value,
            "source": "synthetic fixture", "assumption": "fixture units"}


def fixture():
    scope = {"functionality": "benign indicator", "workload": "fixture workload",
             "operating_conditions": "fixture", "assurance_scope": "candidate only",
             "horizon_months": 24, "volume": 100, "currency": "EUR",
             "price_basis": "fixture constant prices"}
    protocol = {"schema": 1, "kind": "LIFECYCLE_SYSTEM", "protocol_ref": "fixture",
                "baseline_access_ref": "fixture", "scope": scope, "cost_accounting_ref": "fixture"}
    def side(name, effort, cost):
        return {"architecture": name, "configuration": name, "revision": "a" * 40,
                "scope": copy.deepcopy(scope), "input_ref": "fixture",
                "status": "RECORDED", "findings": [], "effort_minutes": quantity(effort),
                "cost_minor_units": {k: quantity(cost) for k in COSTS}}
    return protocol, side("candidate", 70, 75), side("baseline", 100, 100)


class LifecycleComparisonTests(unittest.TestCase):
    def test_exact_targets_are_not_approval(self):
        report = audit(*fixture())
        self.assertTrue(report["declared_scope_matches"])
        self.assertTrue(report["effort"]["target_met_on_declared_inputs"])
        self.assertTrue(report["lifecycle_cost"]["target_met_on_declared_inputs"])
        self.assertEqual(report["effort"]["savings_basis_points_floor"], 3000)
        self.assertEqual(report["lifecycle_cost"]["savings_basis_points_floor"], 2500)
        self.assertFalse(report["approval_asserted"])

    def test_negative_results_and_exact_boundary(self):
        p,c,b = fixture()
        c["effort_minutes"] = quantity(71)
        c["cost_minor_units"]["licenses"] = quantity(500)
        report = audit(p,c,b)
        self.assertFalse(report["effort"]["target_met_on_declared_inputs"])
        self.assertLess(report["lifecycle_cost"]["savings_basis_points_floor"], 0)

    def test_unavailable_cost_is_not_zero(self):
        p,c,b = fixture()
        b["cost_minor_units"]["field_costs"] = quantity(None)
        report = audit(p,c,b)
        self.assertEqual(report["lifecycle_cost"]["status"], "UNAVAILABLE")
        self.assertIn("baseline: cost unavailable: field_costs", report["open_findings"])
        self.assertTrue(report["effort"]["target_met_on_declared_inputs"])

    def test_scope_and_failed_result_prevent_comparison(self):
        for mutate in (lambda x: x["scope"].update(volume=101),
                       lambda x: x.update(status="FAILED", findings=["failed fixture"])):
            p,c,b = fixture()
            mutate(b)
            report = audit(p,c,b)
            self.assertFalse(report["declared_scope_matches"])
            self.assertEqual(report["effort"]["status"], "NOT_COMPARABLE")
            self.assertEqual(report["lifecycle_cost"]["status"], "NOT_COMPARABLE")

    def test_sensitivity_and_zero_baseline(self):
        p,c,b = fixture()
        c["effort_minutes"].update(lower=60, upper=80)
        b["effort_minutes"].update(lower=90, upper=110)
        report = audit(p,c,b)["effort"]
        self.assertEqual(report["sensitivity_basis_points_floor"], [1111, 4545])
        self.assertFalse(report["target_met_at_worst_declared_bounds"])
        b["effort_minutes"] = quantity(0)
        self.assertEqual(audit(p,c,b)["effort"]["status"], "ZERO_BASELINE")

    def test_invalid_records(self):
        for mutate in (
            lambda p,c,b: p.update(schema=True),
            lambda p,c,b: p["scope"].update(horizon_months=0),
            lambda p,c,b: c["effort_minutes"].update(value=True),
            lambda p,c,b: c["effort_minutes"].update(upper=1),
            lambda p,c,b: c["cost_minor_units"].pop("licenses"),
            lambda p,c,b: b.update(status="UNAVAILABLE", findings=["missing"]),
            lambda p,c,b: b.update(revision="wrong"),
        ):
            p,c,b = fixture()
            mutate(p,c,b)
            with self.assertRaises(ValueError):
                audit(p,c,b)

    def test_file_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = [Path(directory) / name for name in ("protocol", "candidate", "baseline")]
            for path, obj in zip(paths, fixture()):
                path.write_bytes(json.dumps(obj).encode())
            report = audit_files(*paths)
            self.assertEqual(report["input_sha256"]["protocol"], digest(paths[0].read_bytes()))
            self.assertEqual(report["status"], "CANDIDATE_COMPARISON_NOT_ACCEPTED")


if __name__ == "__main__":
    unittest.main()
