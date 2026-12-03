# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from observation_data_activation import START, healthy


class HealthTests(unittest.TestCase):
    def setUp(self):
        self.stored = {"status": "STORED_OBSERVATION", "schema": 2,
                       "record": {**START, "quality": 0}, "current_measurement": False}

    def test_retained_record_is_healthy_only_without_measurement_claim(self):
        s = {"store_read": self.stored}
        self.assertTrue(healthy(s, measured_quality_required=False))
        self.assertFalse(healthy(s, measured_quality_required=True))

    def test_wrong_schema_or_promoted_measurement_is_never_accepted(self):
        for changed in ({"schema": 1}, {"schema": 9}, {"current_measurement": True},
                        {"record": {**START, "quality": 1}}, {"status": "UNAVAILABLE"}):
            with self.subTest(changed=changed):
                self.assertFalse(healthy({"store_read": {**self.stored, **changed}},
                                         measured_quality_required=False))


if __name__ == "__main__":
    unittest.main()
