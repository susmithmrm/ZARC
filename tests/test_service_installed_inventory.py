# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from service_installed_inventory import reconcile


class ServiceInventoryTests(unittest.TestCase):
    def setUp(self):
        self.intent = {"controller": "controller-fingerprint", "configuration": "config-fingerprint",
                       "image": "expected-image"}
        self.builds = {"expected-image": {"source_commit": "expected"}, "previous-image": {"source_commit": "prior"}}

    def test_exact_record_reconciles(self):
        result = reconcile(self.intent, self.intent, self.builds)
        self.assertEqual(result["disposition"], "MATCHED_FIXTURE")
        self.assertFalse(result["observed_model"]["selected"])
        self.assertEqual(result["deployment_authorization"], "FIXTURE_DECLARATION_ONLY")

    def test_previous_version_not_replaced_by_desired(self):
        result = reconcile(self.intent, {**self.intent, "image": "previous-image"}, self.builds)
        self.assertEqual(result["field_results"]["image"], "MISMATCH")
        self.assertEqual(result["resolved_observed_component"]["source_commit"], "prior")
        self.assertEqual(result["disposition"], "UNRESOLVED")

    def test_unknown_image_and_missing_configuration(self):
        result = reconcile(self.intent, {**self.intent, "image": "unknown", "configuration": None}, self.builds)
        self.assertEqual(result["field_results"]["configuration"], "MISSING")
        self.assertEqual(result["observed"]["image"], "unknown")
        self.assertIsNone(result["resolved_observed_component"])
        self.assertEqual(result["disposition"], "UNRESOLVED")

    def test_same_unknown_hash_cannot_resolve(self):
        intent = {**self.intent, "image": "unknown"}
        result = reconcile(intent, intent, self.builds)
        self.assertEqual(result["disposition"], "UNRESOLVED")


if __name__ == "__main__":
    unittest.main()
