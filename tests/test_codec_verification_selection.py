# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import subprocess
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from codec_verification_selection import case_result, selection


class SelectionTest(unittest.TestCase):
    def test_baseline_selects_codec_and_records_omissions(self):
        plan = selection(["docs/codec-verification-selection.md"])
        self.assertEqual(plan["selected"], ["observation_codec_contract"])
        self.assertEqual(plan["decisions"]["control_contract"]["state"], "OMITTED")
        self.assertEqual(plan["decisions"]["zephyr_replay"]["state"], "OMITTED")

    def test_shared_contract_change_selects_controller_regression(self):
        for shared in ("include/zarc/control.h", "src/control.c", "CMakeLists.txt", "tests/control_test.c"):
            with self.subTest(shared=shared):
                plan = selection([shared, "src/observation_codec.c"])
                self.assertEqual(plan["selected"], ["observation_codec_contract", "control_contract"])
                self.assertEqual(plan["decisions"]["control_contract"]["inputs"], [shared])

    def test_build_failure_and_unexecuted_case_are_not_passes(self):
        success = subprocess.CompletedProcess("cc", 0, "", "")
        failure = subprocess.CompletedProcess("cc", 1, "", "compile diagnostic")
        self.assertEqual(case_result(failure, None)["state"], "BUILD_FAILED")
        self.assertEqual(case_result(failure, None)["build"]["stderr_tail"], "compile diagnostic")
        self.assertEqual(case_result(success, None)["state"], "NOT_EXECUTED")
        with self.assertRaises(ValueError):
            case_result(failure, success)

    def test_unexpected_output_and_failing_test_retained(self):
        built = subprocess.CompletedProcess("cc", 0, "", "")
        passed = subprocess.CompletedProcess("suite", 0, "", "")
        failed = subprocess.CompletedProcess("suite", 1, "", "assertion source")
        self.assertEqual(case_result(built, passed)["state"], "PASS")
        report = case_result(built, failed, "fixture-binary-hash")
        self.assertEqual(report["state"], "FAIL")
        self.assertEqual(report["execution"]["stderr_tail"], "assertion source")
        self.assertEqual(report["binary_sha256"], "fixture-binary-hash")


if __name__ == "__main__":
    unittest.main()
