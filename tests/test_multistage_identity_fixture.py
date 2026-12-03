# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from multistage_identity_fixture import Handoff, Stage, check


class MultistageIdentityTest(unittest.TestCase):
    def setUp(self):
        self.upstream = Stage("base-stage", "base-team", "base-c", "a" * 64, "b" * 64, "fixture-abi-1", "base-updates")
        self.downstream = Stage("retrofit-stage", "retrofit-team", "extension-c", "c" * 64, "d" * 64,
                                "fixture-abi-1", "retrofit-updates")
        self.handoff = Handoff("handoff-record-1", self.upstream, self.downstream, "base-updates")

    def test_exact_identity_and_responsibility_preserved(self):
        run = check(self.upstream, self.downstream, self.handoff, "external-holder")
        self.assertEqual(run.disposition, "READY_FOR_FIXTURE_REVIEW")
        self.assertEqual((run.upstream, run.downstream), (self.upstream, self.downstream))
        self.assertEqual((run.upstream.update_owner, run.downstream.update_owner),
                         ("base-updates", "retrofit-updates"))
        self.assertEqual(run.final_decision_owner, "external-holder")
        self.assertEqual(run, check(self.upstream, self.downstream, self.handoff, "external-holder"))

    def test_incompatible_interface_remains_unresolved_even_with_a_scoped_handoff(self):
        changed = replace(self.downstream, interface_profile="fixture-abi-2")
        result = check(self.upstream, changed, replace(self.handoff, following=changed), "external-holder")
        self.assertEqual(result.findings, ("INTERFACE_PROFILE_MISMATCH",))
        self.assertEqual(result.downstream, changed)

    def test_old_handoff_cannot_be_reused_after_firmware_or_owner_changes(self):
        for changed in (replace(self.downstream, firmware_sha256="e" * 64),
                        replace(self.downstream, update_owner="new-owner")):
            with self.subTest(changed=changed):
                result = check(self.upstream, changed, self.handoff, "external-holder")
                self.assertEqual(result.findings, ("HANDOFF_SCOPE_MISMATCH",))
                self.assertEqual(result.handoff, self.handoff)

    def test_missing_and_wrong_owner(self):
        result = check(self.upstream, self.downstream, None, "external-holder")
        self.assertEqual((result.disposition, result.findings), ("UNRESOLVED", ("HANDOFF_NOT_RECORDED",)))
        result = check(self.upstream, self.downstream, replace(self.handoff, accountable_actor="bystander"),
                       "external-holder")
        self.assertEqual(result.findings, ("HANDOFF_DECLARED_OWNER_MISMATCH",))

    def test_same_stage_controller_is_not_separately_controlled(self):
        changed = replace(self.downstream, controller=self.upstream.controller)
        result = check(self.upstream, changed, replace(self.handoff, following=changed), "external-holder")
        self.assertEqual(result.findings, ("SEPARATE_STAGE_CONTROL_NOT_SHOWN",))

    def test_empty_or_malformed_identities_refused(self):
        with self.assertRaises(ValueError):
            check(self.upstream, replace(self.downstream, firmware_sha256="fake"), self.handoff, "external-holder")
        with self.assertRaises(ValueError):
            check(self.upstream, self.downstream, self.handoff, "")


if __name__ == "__main__":
    unittest.main()
