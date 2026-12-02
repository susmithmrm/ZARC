"""Negative tests on the real candidate data, without modifying tracked files."""
from copy import deepcopy
import unittest
from verify_candidate import load, validate

class CandidateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load()

    def changed(self, mutate):
        tables, published, prior = deepcopy(self.data)
        mutate(tables)
        with self.assertRaises(ValueError):
            validate(tables,published,prior)

    def test_actual_candidate(self):
        validate(*self.data)

    def test_missing_requirement(self):
        self.changed(lambda t:t["Z12.csv"].pop())

    def test_duplicate_id(self):
        self.changed(lambda t:t["Z12.csv"].append(deepcopy(t["Z12.csv"][0])))

    def test_acceptance_loss(self):
        def mutate(t):
            primary=t["RECONCILIATION.csv"][0]["Primary_successor"]
            next(r for r in t["Z12.csv"] if r["ID"]==primary)["Acceptance"]="generic test"
        self.changed(mutate)

    def test_invalid_parent(self):
        self.changed(lambda t:next(r for r in t["Z12.csv"] if r["Level"]=="L3").update(Parent="missing"))

    def test_missing_need(self):
        self.changed(lambda t:t["NEEDS.csv"].pop())

    def test_missing_scope(self):
        self.changed(lambda t:t["SCOPE-DICTIONARY.csv"].pop())

    def test_false_evidence(self):
        self.changed(lambda t:t["Z12.csv"][0].update(Evidence="PASS"))

    def test_missing_predecessor(self):
        self.changed(lambda t:t["RECONCILIATION.csv"].pop())

    def test_missing_review(self):
        self.changed(lambda t:t["REVIEW-PLAN.csv"].pop())

if __name__ == "__main__":
    unittest.main()
