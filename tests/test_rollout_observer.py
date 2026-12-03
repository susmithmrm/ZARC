# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import copy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from rollout_observer import observe


class RolloutObserverTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads((ROOT / "tests/fixtures/rollout-observer.json").read_text())

    def test_rollout_separates_observed_install_and_health(self):
        result = observe(self.case)
        self.assertEqual([u["state"] for u in result["units"]],
                         ["FIXTURE_ACCEPTED", "RECOVERED", "PLANNED", "UNAVAILABLE"])
        trace = result["trace"]
        self.assertEqual(trace[2]["after"], "INSTALLED_UNACCEPTED")
        self.assertEqual(trace[3]["after"], "FIXTURE_ACCEPTED")
        self.assertEqual(trace[5]["after"], "FAILED")
        self.assertEqual(trace[6]["decision"], "STAGE_BLOCKED_BY_PAUSE")
        self.assertEqual(result["pause"],
                         {"seq": 6, "unit": "bravo", "reason": "FAILED_HEALTH_OR_COMPATIBILITY"})
        self.assertEqual(result["units"][1]["actual_sha256"], "e" * 64)
        self.assertIsNone(result["units"][2]["actual_sha256"])
        self.assertEqual((result["dispatched_operations"], result["formal_acceptance"]), (0, "OPEN"))
        self.assertFalse(result["authority_verified"])

    def test_in_flight_observation_survives_pause(self):
        events = self.case["events"]
        offline = {**events[7], "seq": 4}
        after_pause_install = {**events[4], "seq": 5}
        self.case["events"] = events[:3] + [offline, after_pause_install]
        result = observe(self.case)
        self.assertEqual(result["pause"]["reason"], "UNIT_UNAVAILABLE")
        self.assertEqual(result["units"][1]["state"], "INSTALLED_UNACCEPTED")
        self.assertEqual(result["units"][1]["actual_sha256"], "b" * 64)

    def test_unavailable_never_substitutes_last_identity(self):
        events = self.case["events"]
        self.case["events"] = events[:4] + [{**events[7], "seq": 5, "unit": "alpha"}]
        report = observe(self.case)["units"][0]
        self.assertEqual(report["state"], "UNAVAILABLE")
        self.assertEqual(report["last_observed_sha256"], "a" * 64)
        self.assertIsNone(report["actual_sha256"])

    def test_mismatch_and_incompatible_are_never_accepted(self):
        events = self.case["events"]
        invalid = copy.deepcopy(self.case)
        invalid["events"] = events[:2] + [{**events[2], "actual_sha256": "f" * 64}]
        result = observe(invalid)
        self.assertEqual(result["units"][0]["state"], "FAILED")
        self.assertEqual(result["units"][0]["actual_sha256"], "f" * 64)
        self.assertEqual(result["pause"]["reason"], "UNEXPECTED_INSTALLED_IDENTITY")
        invalid["events"] = events[:3] + [{**events[3], "compatibility": "INCOMPATIBLE"}]
        self.assertEqual(observe(invalid)["units"][0]["state"], "FAILED")

    def test_refuse_health_before_install_or_on_other_identity(self):
        events = self.case["events"]
        for items in (events[:2] + [{**events[3], "seq": 3}],
                      events[:3] + [{**events[3], "actual_sha256": "f" * 64}]):
            with self.subTest(items=items), self.assertRaisesRegex(ValueError, "health identity or transition"):
                observe({**self.case, "events": items})

    def test_refuse_unplanned_recovery_and_non_synthetic_input(self):
        events = self.case["events"]
        with self.assertRaisesRegex(ValueError, "recovery fixture criteria"):
            observe({**self.case, "events": events[:-1] + [{**events[-1], "actual_sha256": "f" * 64}]})
        with self.assertRaisesRegex(ValueError, "synthetic input only"):
            observe({**self.case, "simulation": False})
        with self.assertRaisesRegex(ValueError, "event sequence"):
            observe({**self.case, "events": [{**events[0], "seq": 2}]})


if __name__ == "__main__":
    unittest.main()
