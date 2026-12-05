"""Validate generated need and qualification planning coverage."""
# SPDX-License-Identifier: MIT
import unittest

from tools.generate_validation_plan import ROOT, build


class ValidationPlanTests(unittest.TestCase):
    def test_inventory_and_clause_boundaries(self):
        validation, verification = build(ROOT)
        self.assertEqual(len(validation), 54)
        self.assertEqual(len(verification), 426)
        self.assertEqual(len({r["id"] for r in verification}), 426)
        self.assertTrue(all(r["execution"] == "NOT RUN" for r in verification))
        self.assertTrue(all(r["semantic_coverage"] == "NOT ASSESSED" for r in validation))
        self.assertEqual(sum(bool(r["parent_id"]) for r in verification), 46)
        self.assertTrue(all(not r["gate"] for r in verification if r["parent_id"]))
