# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from supplier_variant_build import CASES, check_variant


class VariantTest(unittest.TestCase):
    def setUp(self):
        self.alpha = CASES["alpha"]["marker"]
        self.bravo = CASES["bravo"]["marker"]
        self.report = "\n".join([self.alpha, *map(str, CASES["alpha"]["demand"])]) + "\n"

    def test_exact_identity_and_oracle(self):
        check_variant("alpha", self.report, self.alpha.encode())

    def test_cross_customer_marker_refused(self):
        with self.assertRaisesRegex(ValueError, "unrelated marker"):
            check_variant("alpha", self.report, (self.alpha + self.bravo).encode())

    def test_unrelated_or_wrong_result_refused(self):
        with self.assertRaisesRegex(ValueError, "identity or demand"):
            check_variant("alpha", self.report.replace("1000", "0"), self.alpha.encode())
        with self.assertRaisesRegex(ValueError, "missing"):
            check_variant("alpha", self.report, b"")


if __name__ == "__main__":
    unittest.main()
