# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Regression tests for candidate-only architecture selection."""
import copy
import sys
import unittest
from pathlib import Path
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

    def test_bad_facts(self):
        model, canonical, catalog, admission = load()
        for key, value, evidence in [
            ("profile.C", True, ["E01"]), ("unknown", True, ["E01"]),
            ("capability.BROKER", "true", ["E01"]),
            ("capability.BROKER", True, ["unknown"]),
            ("approved_requirement_scope_assignment", True, ["E01"]),
        ]:
            with self.subTest(key=key, value=value, evidence=evidence):
                invalid = copy.deepcopy(admission)
                invalid["selection"]["facts"].append({"key": key, "value": value, "evidence": evidence})
                with self.assertRaises(ValueError):
                    report(model, canonical, catalog, invalid)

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
