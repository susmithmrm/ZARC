# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from composition_config_gate import compare, config_values, unique

BOARD = "nucleo_f446re"
POLICY = ROOT / "examples/thermal/product-config.json"
CONFIG = 'CONFIG_BOARD="nucleo_f446re"\nCONFIG_PRINTK=y\nCONFIG_ZTEST=y\n'
DTS = """/dts-v1/;
/ {
    chosen { zephyr,console = &fixture; };
    fixture: fixture { status = "%s"; };
};"""


class BuildConstraints(unittest.TestCase):
    def setUp(self):
        self.policy = json.loads(POLICY.read_bytes())
        self.config = config_values(CONFIG)
        self.console = dict(path="/fixture", status="okay", status_origin="explicit")

    def test_scoped_report(self):
        result = compare(self.policy, BOARD, self.config, lambda: self.console)
        self.assertEqual(result["resolved_console"], self.console)
        self.assertEqual(result["resolved_kconfig"], {"CONFIG_PRINTK": "y", "CONFIG_ZTEST": "y"})
        self.assertEqual(result["physical_execution"], "NOT RUN")

    def test_contradictions(self):
        for config in ({**self.config, "CONFIG_BOARD": '"frdm_k64f"'},
                       {**self.config, "CONFIG_PRINTK": "n"},
                       {"CONFIG_BOARD": self.config["CONFIG_BOARD"], "CONFIG_ZTEST": "y"}):
            with self.subTest(config=config), self.assertRaisesRegex(ValueError, "conflicts"):
                compare(self.policy, BOARD, config, lambda: self.console)
        with self.assertRaisesRegex(ValueError, "node is not enabled"):
            compare(self.policy, BOARD, self.config, lambda: {**self.console, "status": "disabled"})
        with self.assertRaisesRegex(ValueError, "not an allowed"):
            compare(self.policy, "not-listed", self.config, lambda: self.console)

    def test_missing_is_not_explicit_n(self):
        policy = copy.deepcopy(self.policy)
        policy["require_kconfig"]["CONFIG_FIXTURE"] = "n"
        with self.assertRaisesRegex(ValueError, "CONFIG_FIXTURE"):
            compare(policy, BOARD, self.config, lambda: self.console)
        config = config_values(CONFIG + "# CONFIG_FIXTURE is not set\n")
        self.assertEqual(compare(policy, BOARD, config, lambda: self.console)
                         ["resolved_kconfig"]["CONFIG_FIXTURE"], "n")

    def test_ambiguous_inputs(self):
        with self.assertRaisesRegex(ValueError, "duplicate key"):
            json.loads('{"key":1,"key":2}', object_pairs_hook=unique)
        with self.assertRaisesRegex(ValueError, "duplicate key"):
            config_values(CONFIG + "# CONFIG_PRINTK is not set\n")

    @unittest.skipUnless(shutil.which("dtc") and shutil.which("fdtget"), "device-tree-compiler unavailable")
    def test_cli_with_compiled_devicetree(self):
        with tempfile.TemporaryDirectory() as temp:
            config = Path(temp, ".config")
            config.write_text(CONFIG, encoding="utf-8")
            tree = Path(temp, "zephyr.dts")
            for source, expected, status in (
                    (DTS % "okay", 0, "okay"),
                    ((DTS % "okay").replace('status = "okay";', ""), 0, "okay"),
                    (DTS % "disabled", 1, None),
                    ((DTS % "okay").replace("zephyr,console = &fixture;", ""), 1, None)):
                with self.subTest(source=source):
                    tree.write_text(source, encoding="utf-8")
                    run = subprocess.run(
                        [sys.executable, str(ROOT / "tools/composition_config_gate.py"),
                         str(POLICY), BOARD, str(config), str(tree)], capture_output=True, text=True)
                    self.assertEqual(run.returncode, expected, run.stderr)
                    if expected:
                        self.assertEqual(run.stdout, "")
                        self.assertIn("product configuration refused", run.stderr)
                    else:
                        result = json.loads(run.stdout)
                        self.assertEqual(result["resolved_console"]["path"], "/fixture")
                        self.assertEqual(result["resolved_console"]["status"], status)
                        self.assertEqual(set(result["input_sha256"]), {"product", "kconfig", "devicetree"})


if __name__ == "__main__":
    unittest.main()
