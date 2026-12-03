# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from portability_capabilities import INVENTORY, gate, inventory, unique


class TargetCapabilityTests(unittest.TestCase):
    def setUp(self):
        self.raw = json.loads(INVENTORY.read_bytes())
        self.targets = inventory(self.raw)

    def test_current_reference_scope(self):
        self.assertEqual({target["integration"] for target in self.targets.values()},
                         {"NATIVE", "ISOLATED_INTEGRATION", "EXTERNAL_INTEROPERABILITY"})
        for target in ("nucleo_f446re", "frdm_k64f"):
            self.assertEqual(gate(self.targets, target, ["REFERENCE_BUILD"])["blocked"], {})
            self.assertEqual(gate(self.targets, target, ["PHYSICAL_EXECUTION"])["blocked"],
                             {"PHYSICAL_EXECUTION": "OPEN"})
        for target in ("zephyr_native_sim", "qemu", "renode"):
            self.assertEqual(gate(self.targets, target, ["LOGICAL_REPLAY"])["blocked"], {})
            self.assertEqual(gate(self.targets, target, ["PHYSICAL_EXECUTION"])["blocked"],
                             {"PHYSICAL_EXECUTION": "NOT_PROVIDED"})

    def test_external_transport_never_implies_execution(self):
        self.assertFalse(gate(self.targets, "sil_kit", ["RECORDED_OBSERVATION"])["blocked"])
        result = gate(self.targets, "sil_kit", ["RECORDED_OBSERVATION", "LOGICAL_REPLAY"])
        self.assertEqual(result["product_admission"], "NOT GRANTED")
        self.assertEqual(result["blocked"], {"LOGICAL_REPLAY": "NOT_PROVIDED"})

    def test_refuse_contradictory_and_unsupported_claims(self):
        for edit, message in (
                ({"open": ["REFERENCE_BUILD"]}, "contradictory"),
                ({"open": ["PHYSICAL_EXECUTION"]}, "unclassified"),
                ({"reference_evidenced": ["REFERENCE_BUILD","PHYSICAL_EXECUTION"],
                  "open": ["PRODUCT_OPERATION"]}, "outside classified"),
                ({"trace": ["../outside.yml"]}, "missing trace"),
                ({"trace": ["docs/physical-build-candidates.md"]}, "need workflow"),
                ({"integration": "PRODUCTION"}, "unknown integration")):
            with self.subTest(edit=edit), self.assertRaisesRegex(ValueError, message):
                changed = copy.deepcopy(self.raw)
                changed["targets"][0].update(edit)
                inventory(changed)
        with self.assertRaisesRegex(ValueError, "duplicate key"):
            json.loads('{"key":1,"key":2}', object_pairs_hook=unique)

    def test_cli_exit_and_no_admission(self):
        tool = ROOT / "tools/portability_capabilities.py"
        for target, cap, status in (
                ("sil_kit", "RECORDED_OBSERVATION", 0), ("sil_kit", "REFERENCE_BUILD", 1),
                ("nucleo_f446re", "PRODUCT_OPERATION", 1), ("unlisted", "LOGICAL_REPLAY", 2)):
            with self.subTest(target=target, cap=cap):
                run = subprocess.run([sys.executable, str(tool), "--target", target, "--require", cap],
                                     capture_output=True, text=True)
                self.assertEqual(run.returncode, status, run.stderr)
                if status < 2:
                    self.assertEqual(json.loads(run.stdout)["product_admission"], "NOT GRANTED")
                else:
                    self.assertEqual(run.stdout, "")


if __name__ == "__main__":
    unittest.main()
