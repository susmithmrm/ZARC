# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from local_retirement_evidence import authorization, digest


class RetirementTests(unittest.TestCase):
    def setUp(self):
        self.token = bytes(range(32))
        self.binding = {"unit": "benign-test", "credential_sha256": digest(self.token)}

    def test_existing_match_does_not_override_revocation(self):
        self.assertEqual(authorization(self.binding, self.token, revoked=False), "MATCH_LOCAL_FIXTURE")
        self.assertEqual(authorization(self.binding, self.token, revoked=True), "REVOKED_LOCAL_FIXTURE")

    def test_alternate_or_absent_binding_is_not_assumed(self):
        self.assertEqual(authorization(self.binding, b"wrong", revoked=False), "REFUSED_LOCAL_FIXTURE")
        self.assertEqual(authorization(None, self.token, revoked=False), "UNBOUND_LOCAL_FIXTURE")
        with self.assertRaisesRegex(ValueError, "binding schema"):
            authorization({"unit": "benign-test"}, self.token, revoked=False)


if __name__ == "__main__":
    unittest.main()
