# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import copy
import sys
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


if __name__ == "__main__":
    unittest.main()
