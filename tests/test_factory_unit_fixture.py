# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import sys
import unittest
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from factory_unit_fixture import FactoryFixture, Observation, Product


class FactoryFixtureTests(unittest.TestCase):
    def setUp(self):
        self.product = Product("PART-01", "a" * 64, "b" * 64, ("POWER", "SELFTEST"))
        self.sample = Observation("STATION-01", "UNIT-01", "PART-01", "a" * 64, "b" * 64,
                                  (("POWER", "PASS"), ("SELFTEST", "PASS")))
        self.station = FactoryFixture(self.product)

    def test_exact_identity_duplicate_and_repeatability(self):
        first = self.station.verify(self.sample)
        self.assertEqual(first.disposition, "FIXTURE_VERIFIED")
        self.assertEqual(first.expected, self.product)
        self.assertEqual(first.observed, self.sample)
        self.assertEqual(first, FactoryFixture(self.product).verify(self.sample))
        repeated = self.station.verify(self.sample)
        self.assertEqual(repeated.disposition, "UNRESOLVED")
        self.assertEqual(repeated.findings, ("DUPLICATE_SERIAL",))

    def test_unresolved_retains_observed_provenance_without_reserving_serial(self):
        incorrect = replace(self.sample, part="PART-02", firmware_sha256="c" * 64,
                            configuration_sha256="d" * 64, outcomes=(("POWER", "FAIL"),))
        result = self.station.verify(incorrect)
        self.assertEqual(result.disposition, "UNRESOLVED")
        self.assertEqual(result.observed, incorrect)
        self.assertEqual(result.observed.source, "STATION-01")
        self.assertEqual(result.findings, ("PART_MISMATCH", "FIRMWARE_MISMATCH",
                                          "CONFIGURATION_MISMATCH", "REQUIRED_TEST_FAIL:POWER",
                                          "REQUIRED_TEST_MISSING:SELFTEST"))
        self.assertEqual(self.station.verify(self.sample).disposition, "FIXTURE_VERIFIED")

    def test_replacement_does_not_consume_predecessor_on_refusal(self):
        self.station.verify(self.sample)
        replacement = replace(self.sample, serial="UNIT-02", replaces="UNIT-01")
        failed = self.station.verify(replace(replacement, outcomes=(("POWER", "NOT_RUN"),)))
        self.assertIn("REQUIRED_TEST_NOT_RUN:POWER", failed.findings)
        self.assertEqual(self.station.verify(replacement).disposition, "FIXTURE_VERIFIED")
        reused = self.station.verify(replace(replacement, serial="UNIT-03"))
        self.assertEqual(reused.findings, ("INVALID_PREDECESSOR",))

    def test_duplicate_outcome_is_not_silently_overwritten(self):
        with self.assertRaisesRegex(ValueError, "duplicate test outcome"):
            self.station.verify(replace(self.sample, outcomes=(("POWER", "FAIL"), ("POWER", "PASS"))))
        self.assertEqual(self.station.verify(self.sample).disposition, "FIXTURE_VERIFIED")

    def test_wrong_expected_policy_is_refused(self):
        with self.assertRaises(ValueError):
            FactoryFixture(replace(self.product, mandatory_tests=("POWER", "POWER")))

    def test_unknown_test_cannot_replace_mandatory_test(self):
        altered = replace(self.sample, outcomes=(("POWER", "PASS"), ("OTHER", "PASS")))
        self.assertEqual(self.station.verify(altered).findings, ("UNKNOWN_TEST", "REQUIRED_TEST_MISSING:SELFTEST"))


if __name__ == "__main__":
    unittest.main()
