# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import copy
import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from swe2_feasibility import evaluate
from wp01_graph import load_json


class FeasibilityTests(unittest.TestCase):
    def setUp(self):
        self.manifest = load_json(ROOT / "config/targets/native-sim-companion.json")
        self.evidence = {
            "status": "NATIVE_LINK_STORAGE_EVIDENCE_NOT_ADMITTED",
            "evidence_commit": "synthetic test evidence",
            "profiles": [{"profile": "companion", "queues": [
                {"queue": "test", "storage": {"source_declared_slots": 2, "storage_bytes": 112},
                 "objects": [{"bytes": 72}]}]}]}

    def test_conditional_only(self):
        original = copy.deepcopy(self.manifest)
        result = evaluate(self.manifest, self.evidence)
        self.assertEqual(self.manifest, original)
        self.assertEqual(result["status"], "CONDITIONAL_ALTERNATIVE_ANALYSIS_NOT_ADMITTED")
        self.assertEqual(result["retained_synchronous"]["remaining_nominal_deadline_after_timeout_allowance_us"], 0)
        self.assertFalse(result["retained_synchronous"]["supported_response_time_analysis"])
        self.assertEqual(result["timing_verdict"], "OPEN_NO_APPROVED_BOUNDS")
        rows = result["candidate_nonblocking"]["scenarios"]
        self.assertEqual(rows[0]["response_analysis"]["controller_owner"]["response_us"], 1100)
        self.assertEqual(rows[0]["response_analysis"]["virtual_device"]["response_us"], 1600)
        self.assertTrue(rows[0]["conditional_completion_before_next_nominal_release"])
        self.assertFalse(rows[-1]["conditional_individual_deadlines"])
        self.assertEqual(result["static_queue_backing_bytes"], 112)
        self.assertEqual(result["static_queue_object_bytes"], 72)

    def test_reject_unresolved_storage(self):
        self.evidence["profiles"][0]["queues"][0]["storage"] = None
        with self.assertRaises(ValueError):
            evaluate(self.manifest, self.evidence)


if __name__ == "__main__":
    unittest.main()
