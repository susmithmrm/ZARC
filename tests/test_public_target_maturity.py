# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools/public_target_maturity.py"
SNAPSHOT = ROOT / "examples/thermal/historical-build-maturity.json"
RAW = SNAPSHOT.read_bytes()
DATA = json.loads(RAW)
REV = DATA["source_commit"]
sys.path.insert(0, str(TOOL.parent))
from public_target_maturity import project


class Maturity(unittest.TestCase):
    def test_exact_public_projection(self):
        matrix = project(RAW, REV)
        self.assertFalse(matrix["release_approved"])
        self.assertEqual(len(matrix["records"]), 2)
        for actual, expected in zip(matrix["records"], DATA["records"], strict=True):
            self.assertEqual(actual["configuration"]["board"], expected["board"])
            self.assertEqual(actual["configuration"]["elf_sha256"], expected["elf_sha256"])
            self.assertIsNone(actual["configuration"]["hardware_revision"])
            self.assertEqual(actual["capabilities"]["cross_compile_reference"], "BUILD_ONLY")
            self.assertEqual(actual["transport"], "NOT_EVALUATED")
            self.assertEqual(actual["capabilities"]["simulation_on_exact_configuration"], "NOT_RUN")
            self.assertEqual(actual["capabilities"]["physical_validation"], "NOT_RUN")
            self.assertEqual(actual["capabilities"]["independent_qualification"], "OPEN")
            self.assertEqual(actual["capabilities"]["production_support"],
                             "UNSUPPORTED_IN_THIS_CANDIDATE_SCOPE")

    def test_rejects_relabelled_scope_mixed_identity_and_promotion(self):
        mutations = (
            lambda d: d.update(release_state="APPROVED"),
            lambda d: d["records"][0].update(measurement_scope="QUALIFIED"),
            lambda d: d["records"][1].update(source_commit="0" * 40),
            lambda d: d["records"][1].update(elf_sha256=d["records"][0]["elf_sha256"]),
            lambda d: d["records"][0].pop("config_sha256"),
        )
        for mutate in mutations:
            data = deepcopy(DATA)
            mutate(data)
            with self.assertRaises(ValueError):
                project(json.dumps(data).encode(), REV)
        with self.assertRaises(ValueError):
            project(RAW, "0" * 40)

    def test_cli_matches_all_generated_records(self):
        output = subprocess.check_output([sys.executable, str(TOOL), str(SNAPSHOT),
                                          "--evidence-revision", REV], text=True, timeout=10)
        self.assertEqual(json.loads(output), project(RAW, REV))


if __name__ == "__main__":
    unittest.main()
