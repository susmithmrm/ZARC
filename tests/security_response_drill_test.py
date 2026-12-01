# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import copy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from security_response_drill import STAGES, validate


class SecurityResponseDrillTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = ROOT / "tests" / "fixtures" / "security" / "synthetic-advisory.json"
        cls.case = json.loads(path.read_text(encoding="utf-8"))

    def test_synthetic_response_records_every_stage_without_sending(self):
        report = validate(self.case)
        self.assertEqual(report["status"], "SYNTHETIC_DRILL_VALIDATED_NOT_INCIDENT_EVIDENCE")
        self.assertEqual(report["stage_order"], list(STAGES))
        self.assertEqual(report["affected_releases"], ["fixture-release-1"])
        self.assertFalse(report["external_notifications_sent"])

    def test_rejects_real_or_external_actions(self):
        for field, value in (("synthetic", False), ("external_notifications_sent", True)):
            case = copy.deepcopy(self.case)
            case[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate(case)

    def test_rejects_missing_or_reordered_decisions(self):
        case = copy.deepcopy(self.case)
        case["stages"].pop()
        with self.assertRaisesRegex(ValueError, "all response stages"):
            validate(case)
        case = copy.deepcopy(self.case)
        case["stages"][0], case["stages"][1] = case["stages"][1], case["stages"][0]
        with self.assertRaisesRegex(ValueError, "out of order"):
            validate(case)

    def test_rejects_ambiguous_release_impact(self):
        case = copy.deepcopy(self.case)
        case["affected_releases"] = []
        with self.assertRaisesRegex(ValueError, "affected release"):
            validate(case)


if __name__ == "__main__":
    unittest.main()
