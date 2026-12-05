import unittest

from engineering.local_exchange.cases import load_case
from engineering.local_exchange.change_impact import assess_impact
from engineering.local_exchange.model import load_workspace
from engineering.local_exchange.permissions import build_view, check_permission_case
from engineering.local_exchange.trace import build_trace
from tests.local_exchange.helpers import CASES, WORKSPACE


class ImpactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workspace = load_workspace(WORKSPACE)
        cls.case = load_case(CASES / "H0-03.json")
        cls.result = assess_impact(cls.workspace, cls.case)

    def test_impact_matches_oracle(self):
        self.assertEqual(self.result["verdict"], "PASS", self.result["oracle_differences"])
        self.assertTrue(self.result["oracle_match"])
        self.assertTrue(self.result["declaration_matches"])

    def test_affected_unaffected_unresolved_sets(self):
        self.assertEqual(self.result["affected_requirements"], ["REQ-CHARGE-001"])
        self.assertEqual(self.result["unaffected_requirements"], ["REQ-THERM-001"])
        self.assertEqual(self.result["unresolved_requirements"], ["REQ-COMMS-001", "REQ-DIAG-001"])

    def test_evidence_states_preserve_identity_and_source_verdict(self):
        states = {item["evidence_id"]: item for item in self.result["evidence"]}
        self.assertEqual(states["EVD-CHARGE-001"]["state"], "INVALIDATED")
        self.assertEqual(states["EVD-THERM-001"]["state"], "RETAINED")
        self.assertEqual(states["EVD-COMMS-001"]["state"], "HELD")
        for item in states.values():
            self.assertTrue(item["source_verdict_unchanged"])
            self.assertTrue(item["identity_preserved"])
            self.assertEqual(len(item["artifact_sha256"]), 64)

    def test_unresolved_claims_block_the_gate(self):
        self.assertEqual(self.result["acceptance_gate"], "BLOCKED")
        self.assertFalse(self.result["regression_selection"]["reduction_allowed"])
        self.assertEqual(
            self.result["regression_selection"]["unresolved"],
            ["VER-COMMS-001", "VER-DIAG-001"],
        )

    def test_no_recipient_acceptance_is_recorded(self):
        self.assertTrue(
            all(item["recipient_decision"] == "NOT_RECORDED" for item in self.result["decisions"])
        )


class PermissionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workspace = load_workspace(WORKSPACE)
        cls.case = load_case(CASES / "H0-04.json")
        cls.internal, cls.internal_audit = build_view(cls.workspace, "internal-review")
        cls.supplier, cls.supplier_audit = build_view(cls.workspace, "supplier-export")

    def test_internal_view_contains_restricted_field(self):
        fields = {f"{fact['subject_id']}.{fact['attribute']}" for fact in self.internal["facts"]}
        self.assertIn("ITM-VCU-001.supplier_cost", fields)
        self.assertEqual(self.internal["denied_count"], 0)

    def test_supplier_view_denies_restricted_field_without_value(self):
        fields = {f"{fact['subject_id']}.{fact['attribute']}" for fact in self.supplier["facts"]}
        self.assertNotIn("ITM-VCU-001.supplier_cost", fields)
        self.assertEqual(self.supplier["denied_count"], 1)
        self.assertNotIn('"value":412.5', str(self.supplier))
        reasons = {item["reason"] for item in self.supplier_audit["denials"]}
        self.assertIn("SENSITIVITY_NOT_PERMITTED", reasons)
        self.assertTrue(all(item["value_disclosed"] is False for item in self.supplier_audit["denials"]))

    def test_permission_case_passes(self):
        result = check_permission_case(
            self.internal,
            self.supplier,
            self.supplier_audit,
            self.case,
        )
        self.assertEqual(result["verdict"], "PASS", result["checks"])


class TraceabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = build_trace(load_workspace(WORKSPACE))

    def test_closure_is_blocked_by_unresolved_claims(self):
        self.assertEqual(self.result["closure"], "BLOCKED")
        self.assertEqual(self.result["acceptance_state"], "NOT RUN")
        self.assertEqual(self.result["counts"]["requirements"], 4)
        self.assertEqual(self.result["counts"]["unresolved"], 2)

    def test_unresolved_requirements_are_expected(self):
        unresolved = {
            row["requirement_id"] for row in self.result["requirements"] if row["status"] == "UNRESOLVED"
        }
        self.assertEqual(unresolved, {"REQ-COMMS-001", "REQ-DIAG-001"})

    def test_no_orphan_records(self):
        self.assertEqual(self.result["orphans"], {"designs": [], "verifications": [], "evidence": []})

    def test_c0_declaration_asserts_no_claim(self):
        self.assertEqual(self.result["conformance"]["level"], "C0")
        self.assertFalse(self.result["conformance"]["claims_evidence"])


if __name__ == "__main__":
    unittest.main()
