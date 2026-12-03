# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from host_distro_reconcile import ADAPTERS, SCENARIOS, identify


class RunnerIdentity(unittest.TestCase):
    def setUp(self):
        self.source = "a" * 40
        self.sha = "b" * 64
        self.runner = dict(version="22.04", id="ubuntu", machine="x86_64", kernel="test-only",
                           source_commit=self.source, artifact_sha256=self.sha)
        self.summary = dict(source_commit=self.source, artifact_sha256=self.sha,
                            semantic_match="EXACT_LOGICAL_FRAMES", adapters=ADAPTERS,
                            verified_live_methods={"GET": 200, "POST": 405}, qualification_asserted=False,
                            physical_execution="NOT RUN",
                            scenarios=[dict(scenario=s, frames=5, live_execution_id=s) for s in SCENARIOS])

    def test_require_exact_config_and_binary(self):
        ids = identify(self.summary, self.runner, "22.04", self.source, self.sha)
        self.assertEqual(list(ids), list(SCENARIOS))
        with self.assertRaisesRegex(ValueError, "runner identity"):
            identify(self.summary, self.runner, "24.04", self.source, self.sha)
        with self.assertRaisesRegex(ValueError, "runner identity"):
            identify(self.summary, self.runner, "22.04", self.source, "c" * 64)

    def test_refuse_mutated_or_incomplete_adapters(self):
        for changed in (dict(verified_live_methods={"GET": 200, "POST": 200}),
                        dict(qualification_asserted=True), dict(physical_execution="PASS")):
            with self.assertRaisesRegex(ValueError, "summary"):
                identify({**self.summary, **changed}, self.runner, "22.04", self.source, self.sha)
        with self.assertRaisesRegex(ValueError, "scenario"):
            identify({**self.summary, "scenarios": self.summary["scenarios"][:-1]},
                     self.runner, "22.04", self.source, self.sha)


if __name__ == "__main__":
    unittest.main()
