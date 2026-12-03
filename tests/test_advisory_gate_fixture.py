# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import sys
import unittest
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from advisory_gate_fixture import Advisory, evaluate


class AdvisoryGateFixture(unittest.TestCase):
    def setUp(self):
        self.advisory = Advisory("SYNTH-01", "fixture-decoder", frozenset({"1.0", "1.1"}),
                                 "fixture-maintainer", "PENDING", "PENDING", None)

    def test_exact_component_and_version(self):
        other = {"unrelated": "1.0"}
        self.assertEqual(evaluate(self.advisory, "fixture-r1", other)[-2:],
                         ("INVENTORY_UNRESOLVED", True))
        current = {"fixture-decoder": "1.0", "unrelated": "2.0"}
        self.assertEqual(evaluate(self.advisory, "fixture-r1", current)[-2:],
                         ("DECISION_UNRESOLVED", True))
        replaced = {"fixture-decoder": "1.2", "unrelated": "1.0"}
        self.assertEqual(evaluate(self.advisory, "fixture-r2", replaced)[-2:],
                         ("VERSION_NOT_AFFECTED_IN_FIXTURE", False))

    def test_complete_triage_requires_verification(self):
        current = {"fixture-decoder": "1.0"}
        fixed = replace(self.advisory, remediation_decision="FIX", notification_decision="NOTIFY")
        self.assertEqual(evaluate(fixed, "fixture-r1", current)[-2:],
                         ("VERIFICATION_UNRESOLVED", True))
        verified = replace(fixed, verification="fixture-test-record")
        self.assertEqual(evaluate(verified, "fixture-r1", current),
                         ("fixture-r1", "SYNTH-01", "fixture-decoder", "1.0", "fixture-maintainer",
                          "NOTIFY", "FIX", "fixture-test-record", "DECISIONS_RECORDED_IN_FIXTURE", False))

    def test_unowned_intake_refused(self):
        with self.assertRaises(ValueError):
            evaluate(replace(self.advisory, owner=""), "fixture-r1", {})


if __name__ == "__main__":
    unittest.main()
