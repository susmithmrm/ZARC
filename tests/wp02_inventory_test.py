# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from wp01_graph import load_json
from wp02_inventory import compare


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.record = load_json(ROOT / "docs/detailed-design/companion-build-log-extract.json")
        self.manifest = load_json(ROOT / "config/targets/native-sim-companion.json")

    def test_reviewed_inventory(self):
        result = compare(self.record, self.manifest)
        self.assertEqual(result["status"], "INCOMPLETE_INVENTORY_NOT_ADMITTED")
        self.assertEqual(result["declared_application_stack_bytes"], 10240)
        self.assertEqual(result["reported_application_stack_bytes"], 10240)
        self.assertEqual(result["additional_configured_stack_bytes"], 3328)
        self.assertEqual(result["application_stack_declaration_mismatches"], [])
        self.assertEqual(len(result["additional_native_stack_settings"]), 3)

    def test_mismatch_and_missing_context(self):
        record = copy.deepcopy(self.record)
        record["inventory"]["resolved_settings"]["CONFIG_MAIN_STACK_SIZE"] = "4096"
        self.assertEqual(compare(record, self.manifest)["application_stack_declaration_mismatches"],
                         ["controller_owner"])
        del record["inventory"]["resolved_settings"]["CONFIG_ISR_STACK_SIZE"]
        with self.assertRaises(ValueError):
            compare(record, self.manifest)
        record = copy.deepcopy(self.record)
        record["inventory"]["elf_symbols"]["worker_stack"] = [2048, 2048]
        with self.assertRaises(ValueError):
            compare(record, self.manifest)


    def test_manifest_validation_rejects_duplicate_task_names(self):
        invalid = copy.deepcopy(self.manifest["tasks"][0])
        invalid["stack_bytes"] = 1
        duplicate = copy.deepcopy(self.manifest)
        duplicate["tasks"] = [invalid, copy.deepcopy(self.manifest["tasks"][0]),
                              copy.deepcopy(self.manifest["tasks"][1])]
        with self.assertRaisesRegex(ValueError, "task identity/context"):
            compare(self.record, duplicate)

    def test_manifest_validation_rejects_invalid_task_budget(self):
        invalid = copy.deepcopy(self.manifest)
        invalid["tasks"][0]["stack_bytes"] = 0
        with self.assertRaisesRegex(ValueError, "missing positive task budget"):
            compare(self.record, invalid)

    def test_cli_rejects_duplicate_and_nonfinite_json(self):
        valid_record = json.dumps(self.record)
        valid_manifest = json.dumps(self.manifest)
        duplicate_record = valid_record.replace(
            '"kind": "REVIEWED_CI_LOG_EXTRACT"',
            '"kind": "UNREVIEWED", "kind": "REVIEWED_CI_LOG_EXTRACT"', 1)
        nonfinite_manifest = valid_manifest[:-1] + ',"extension_note":Infinity}'
        cases = (("duplicate", duplicate_record, valid_manifest,
                  "duplicate JSON field: kind"),
                 ("nonfinite", valid_record, nonfinite_manifest,
                  "nonfinite JSON number: Infinity"))
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            record = root / "record.json"
            manifest = root / "manifest.json"
            output = root / "inventory.json"
            for label, record_text, manifest_text, message in cases:
                record.write_text(record_text)
                manifest.write_text(manifest_text)
                with self.subTest(label=label):
                    result = subprocess.run(
                        [sys.executable, str(ROOT / "tools/wp02_inventory.py"),
                         str(record), str(manifest), "--out", str(output)],
                        capture_output=True, text=True, check=False)
                    self.assertEqual(result.returncode, 1)
                    self.assertIn(message, result.stderr)
                    self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
