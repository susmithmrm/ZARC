# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import sys
import tempfile
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from swe2_native_evidence import indexed, inspect, read_settings, safe_path, suite_inventory
from wp01_graph import digest


class NativeEvidenceTests(unittest.TestCase):
    def test_missing_tamper_and_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            record = {"path": "native.map", "bytes": 3, "sha256": digest(b"abc")}
            self.assertEqual(inspect(root, record), "NOT_ARCHIVED")
            (root / "native.map").write_bytes(b"abc")
            self.assertEqual(inspect(root, record), "HASH_MATCH")
            (root / "native.map").write_bytes(b"abd")
            with self.assertRaisesRegex(ValueError, "digest"):
                inspect(root, record)

    def test_invalid_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("../outside", "/outside", "nested/../../outside", "a\\b"):
                with self.assertRaises(ValueError):
                    safe_path(Path(tmp), name)

    def test_duplicate_evidence(self):
        row = {"path": "file", "bytes": 0, "sha256": digest(b"")}
        with self.assertRaises(ValueError):
            indexed([row, row])

    def test_native_execution_status_not_promoted(self):
        rows = suite_inventory({"testsuites": [
            {"name": "executed", "status": "passed", "testcases": [{"status": "passed"}]},
            {"name": "compile_only", "status": "notrun", "testcases": [{"status": "notrun"}]},
            {"name": "unknown", "testcases": [{}]},
        ]})
        self.assertEqual([r["reported_status"] for r in rows], ["passed", "notrun", None])
        self.assertEqual(rows[1]["case_status_counts"], {"notrun": 1})
        self.assertEqual(rows[2]["cases_without_status"], 1)
        self.assertTrue(all(r["acceptance"] == "NOT_ASSERTED" for r in rows))
        with self.assertRaises(ValueError):
            suite_inventory({"testsuites": []})

    def test_config_unknown_and_conflict(self):
        self.assertEqual(read_settings("CONFIG_A=y\n# CONFIG_B is not set\n"),
                         {"CONFIG_A": "y", "CONFIG_B": "n"})
        with self.assertRaises(ValueError):
            read_settings("CONFIG_A=y\n# CONFIG_A is not set\n")


if __name__ == "__main__":
    unittest.main()
