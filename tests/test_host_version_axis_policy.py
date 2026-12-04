# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from host_version_axis_policy import TARGET, classify


class AxisTests(unittest.TestCase):
    def setUp(self):
        self.sha = "a" * 64
        self.decl = {"release": [1, 4, 1], "compatibility": 1, "security_epoch": 4,
                     "target": TARGET, "image_sha256": self.sha}

    def test_release_number_does_not_override_epoch(self):
        self.assertEqual(classify(self.decl, self.sha, signature_verified=True),
                         "ELIGIBLE_HOST_FIXTURE_REPLAY")
        self.assertEqual(classify({**self.decl, "release": [99, 0, 0], "security_epoch": 3},
                                  self.sha, signature_verified=True), "EPOCH_FLOOR_REFUSAL")

    def test_older_release_at_same_epoch_requires_separate_approval(self):
        self.assertEqual(classify({**self.decl, "release": [1, 3, 0]}, self.sha,
                                  signature_verified=True), "RECOVERY_APPROVAL_REQUIRED")

    def test_signature_identity_target_and_compatibility_remain_separate(self):
        for change, observed, sig, outcome in (
                ({}, self.sha, False, "SIGNATURE_NOT_VERIFIED"),
                ({}, "b" * 64, True, "IMAGE_MISMATCH"),
                ({"target": "other-host"}, self.sha, True, "TARGET_INCOMPATIBLE"),
                ({"compatibility": 2}, self.sha, True, "INTERFACE_INCOMPATIBLE")):
            with self.subTest(outcome=outcome):
                self.assertEqual(classify({**self.decl, **change}, observed, signature_verified=sig), outcome)


if __name__ == "__main__":
    unittest.main()
