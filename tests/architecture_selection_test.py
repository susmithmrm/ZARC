# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Regression tests for candidate-only architecture selection."""
import copy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from architecture_selection import blockers, evaluate, load, report


class SelectionTest(unittest.TestCase):
    def test_current_companion(self):
        model, canonical, catalog, admission = load()
        result = report(model, canonical, catalog, admission)
        self.assertEqual(result["status"], "NOT_ADMITTED")
        self.assertEqual(len(result["requirements"]), len(canonical))
        self.assertEqual(len(result["expression_results"]), len(model["rules"]))
        self.assertEqual({r["requirement"] for r in result["requirements"]
                          if r["disposition"] == "PORTFOLIO_RETAINED"},
                         set(model["portfolio_nonwaivable"]))
        self.assertTrue(all(r["acceptance"] == "NOT RUN" and r["applicability_approval"] == "OPEN"
                            for r in result["requirements"]))
        self.assertIsNone(result["expression_results"]["ALL"])

    def test_requirement_rows_preserve_allocation_and_verification(self):
        model, canonical, catalog, admission = load()
        result = report(model, canonical, catalog, admission)
        requirements = {row["ID"]: row for row in canonical}
        allocation = {rid: component["id"] for component in catalog["components"]
                      for rid in component["requirements"]}
        designs = {item["requirement"]: item for component in catalog["components"]
                   for item in component["design_review"]}
        expected = {
            "ZARC-SYS-001": (None, "MANDATORY_SCOPE_UNRESOLVED"),
            "ZARC-SYS-008": (None, "UNRESOLVED"),
            "ZARC-RT-010": (False, "CANDIDATE_NOT_SELECTED_REVIEW"),
            "ZARC-RT-018": (True, "CANDIDATE_SELECTED_REVIEW"),
            "ZARC-PL-006": (None, "PORTFOLIO_RETAINED"),
        }
        rows = {row["requirement"]: row for row in result["requirements"]}
        for rid, row in rows.items():
            with self.subTest(requirement=rid):
                self.assertEqual(row["component"], allocation[rid])
                self.assertEqual(row["expression"], requirements[rid]["Profiles"])
                self.assertEqual(row["verification_id"], requirements[rid]["Verification_ID"])
                self.assertEqual(row["scope_proposal"], designs[rid]["scope_proposal"])
                self.assertEqual(row["acceptance"], "NOT RUN")
                self.assertEqual(row["acceptance"], requirements[rid]["Evidence"])
                self.assertEqual(row["applicability_approval"], "OPEN")
        for rid, (value, disposition) in expected.items():
            with self.subTest(representative=rid):
                self.assertIs(rows[rid]["candidate_value"], value)
                self.assertEqual(rows[rid]["disposition"], disposition)

    def test_selected_broker_with_unresolved_prerequisites_is_blocked(self):
        model, canonical, catalog, admission = load()
        admission["selection"]["facts"].extend([
            {"key": "capability.BROKER", "value": True, "evidence": ["E01"],
             "scope": "synthetic regression scenario"},
            {"key": "capability.HOST", "value": False, "evidence": ["E01"],
             "scope": "synthetic regression scenario"},
        ])
        result = report(model, canonical, catalog, admission)
        self.assertIs(result["expression_results"]["SELECTED:BROKER"], True)
        self.assertIn(("SELECTED:BROKER", "SELECTED:HOST"),
                      {tuple(item) for item in result["dependency_blockers"]})
        self.assertIn(("SELECTED:BROKER", "SELECTED:TRANSPORT"),
                      {tuple(item) for item in result["dependency_blockers"]})
        broker_rows = [row for row in result["requirements"]
                       if row["expression"] == "SELECTED:BROKER"]
        self.assertTrue(broker_rows)
        self.assertTrue(all(row["candidate_value"] is True
                            and row["disposition"] == "CANDIDATE_BLOCKED"
                            for row in broker_rows))

    def test_structural_input_tampering_is_rejected(self):
        model, canonical, catalog, admission = load()
        invalid = copy.deepcopy(canonical)
        invalid[0]["ID"] = "UNKNOWN_REQUIREMENT"
        with self.assertRaisesRegex(ValueError, "allocation mismatch"):
            report(model, invalid, catalog, admission)
        invalid = copy.deepcopy(canonical)
        invalid[0]["Profiles"] = "UNKNOWN_EXPRESSION"
        with self.assertRaisesRegex(ValueError, "selection dictionary mismatch"):
            report(model, invalid, catalog, admission)
        invalid = copy.deepcopy(catalog)
        invalid["components"][0]["requirements"].pop()
        with self.assertRaisesRegex(ValueError, "allocation mismatch"):
            report(model, canonical, invalid, admission)
        invalid = copy.deepcopy(catalog)
        invalid["components"][0]["design_review"][0]["requirement"] = "UNKNOWN_REQUIREMENT"
        with self.assertRaisesRegex(ValueError, "allocation mismatch"):
            report(model, canonical, invalid, admission)
        invalid = copy.deepcopy(catalog)
        first, second = [component for component in invalid["components"]
                         if component["requirements"]][:2]
        first["requirements"][0], second["requirements"][0] = (
            second["requirements"][0], first["requirements"][0])
        with self.assertRaisesRegex(ValueError, "allocation mismatch"):
            report(model, canonical, invalid, admission)
        invalid = copy.deepcopy(admission)
        invalid["selection"]["facts"].append(copy.deepcopy(invalid["selection"]["facts"][0]))
        with self.assertRaisesRegex(ValueError, "invalid or unproven candidate fact"):
            report(model, canonical, catalog, invalid)

    def test_duplicate_evidence_and_component_ids_fail_closed(self):
        model, canonical, catalog, admission = load()
        invalid = copy.deepcopy(admission)
        invalid["evidence"].append(copy.deepcopy(invalid["evidence"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate evidence ID"):
            report(model, canonical, catalog, invalid)
        invalid = copy.deepcopy(catalog)
        invalid["components"].append(copy.deepcopy(invalid["components"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate component ID"):
            report(model, canonical, invalid, admission)

    def test_load_rejects_duplicate_and_nonfinite_json(self):
        with tempfile.TemporaryDirectory() as d:
            real = Path(d)
            for raw in ('{"rules":[],"rules":[]}', '{"rules":NaN}'):
                with self.subTest(raw=raw):
                    (real / "selection-model.json").write_text(raw, encoding="utf-8")
                    with mock.patch("architecture_selection.REAL", real):
                        with self.assertRaises(ValueError):
                            load()

    def test_bad_facts(self):
        model, canonical, catalog, admission = load()
        for key, value, evidence, scope in [
            ("profile.C", True, ["E01"], "synthetic"),
            ("unknown", True, ["E01"], "synthetic"),
            ("capability.BROKER", "true", ["E01"], "synthetic"),
            ("capability.BROKER", True, ["unknown"], "synthetic"),
            ("capability.BROKER", True, "E01", "synthetic"),
            ("capability.BROKER", True, [], "synthetic"),
            ("capability.BROKER", True, ["E01", "E01"], "synthetic"),
            ("capability.BROKER", True, [1], "synthetic"),
            ("capability.BROKER", True, ["E01"], ""),
            ("capability.BROKER", True, ["E01"], None),
            ("approved_requirement_scope_assignment", True, ["E01"], "synthetic"),
        ]:
            with self.subTest(key=key, value=value, evidence=evidence, scope=scope):
                invalid = copy.deepcopy(admission)
                invalid["selection"]["facts"].append(
                    {"key": key, "value": value, "evidence": evidence, "scope": scope})
                with self.assertRaises(ValueError):
                    report(model, canonical, catalog, invalid)

    def test_malformed_evidence_and_component_ids_fail_closed(self):
        model, canonical, catalog, admission = load()
        for identifier in ("", None, 1):
            with self.subTest(evidence_id=identifier):
                invalid = copy.deepcopy(admission)
                invalid["evidence"][0]["id"] = identifier
                with self.assertRaisesRegex(ValueError, "invalid evidence ID"):
                    report(model, canonical, catalog, invalid)
            with self.subTest(component_id=identifier):
                invalid = copy.deepcopy(catalog)
                invalid["components"][0]["id"] = identifier
                with self.assertRaisesRegex(ValueError, "invalid component ID"):
                    report(model, canonical, invalid, admission)

    def test_transitive_dependency(self):
        def rule(key, deps):
            return {"operator": "FACT", "inputs": [key], "prerequisites": deps,
                    "conditional_facts": [], "conditional_dependencies": []}
        rules = {"a": rule("a", ["b"]), "b": rule("b", ["c"]), "c": rule("c", [])}
        self.assertEqual(blockers(rules, {"a": True, "b": True}),
                         {("b", "c"), ("a", "b")})
        self.assertEqual(blockers(rules, {"a": True, "b": True, "c": True}), set())
        with self.assertRaises(ValueError):
            evaluate(rules["a"], {"a": 1})


if __name__ == "__main__":
    unittest.main()
