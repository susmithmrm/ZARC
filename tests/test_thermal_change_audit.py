# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from thermal_change_audit import CONFIGURATIONS, EXPECTED, summarize


class ChangeAuditTest(unittest.TestCase):
    def test_only_single_config_parameter_differs(self):
        changed = {key for key, value in CONFIGURATIONS["before"].items()
                   if value != CONFIGURATIONS["after"][key]}
        self.assertEqual(changed, {"on_mc"})

    def test_positive_host_result_does_not_authorize_release(self):
        report = summarize(EXPECTED)
        self.assertEqual(report["differing_generations"], [1])
        self.assertEqual(report["impact_assumptions"]["software"]["state"], "HOST_OBSERVED")
        for key in ("hardware", "timing", "independence", "program"):
            self.assertEqual(report["impact_assumptions"][key]["state"], "OPEN")
        self.assertEqual(report["release_disposition"], "BLOCKED_PENDING_REQUIRED_REVERIFICATION")

    def test_unexpected_or_missing_changes_fail_verification(self):
        with self.assertRaisesRegex(ValueError, "differ"):
            summarize({"before": EXPECTED["before"], "after": EXPECTED["before"]})


if __name__ == "__main__":
    unittest.main()
