# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
FIXTURE = ROOT / "lab" / "dbc-migration" / "bench-count.dbc"
sys.path.insert(0, str(TOOLS))

from compose import validate
from dbc_count_migration import migrate


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


class DbcMigrationTest(unittest.TestCase):
    def setUp(self):
        self.raw = FIXTURE.read_bytes()

    def test_exact_native_count_contract_and_source_metadata(self):
        result = migrate(self.raw, digest(self.raw))
        self.assertEqual(result["source_version"], "bench-count-v1")
        self.assertEqual(result["source_roles"], {"source": "Counter", "sink": "Observer"})
        self.assertEqual(result["frame"], {"id": 256, "name": "BenchFrame", "length_bytes": 2})
        self.assertEqual(result["signal"],
                         {"name": "BenchCount", "start_bit": 0, "bits": 8, "unsigned": True,
                          "byte_order": "intel-little-endian", "factor": 2, "offset": 3,
                          "minimum": 3, "maximum": 513, "unit": "count",
                          "initial_value": None, "invalid_value": None})
        native = validate(result["native_plan"])
        [contract] = native["contracts"]
        self.assertEqual((contract["type"], contract["unit"], contract["min"], contract["max"]),
                         ("u32", "count", 3, 513))
        [binding] = native["bindings"]
        self.assertEqual((binding["source"]["instance"], binding["sink"]["instance"]), ("source", "sink"))
        self.assertFalse(result["unattended_admission"])

    def test_unsupported_layout_roles_or_unit_are_refused(self):
        for old, new in ((b"@1+", b"@0+"), (b"@1+", b"@1-"), (b"0|8", b"12|8"),
                         (b"Counter\n", b"Observer\n"), (b'"count"', b'"rpm"')):
            with self.subTest(old=old, new=new), self.assertRaises(ValueError):
                bad = self.raw.replace(old, new)
                migrate(bad, digest(bad))

    def test_unrepresentable_scaling_and_ranges_are_refused(self):
        for old, new in ((b"(2,3)", b"(0.5,3)"), (b"(2,3)", b"(0,3)"), (b"3|513", b"3|512"),
                         (b"BO_ 256", b"BO_ 2048")):
            with self.subTest(old=old, new=new), self.assertRaises(ValueError):
                bad = self.raw.replace(old, new)
                migrate(bad, digest(bad))

    def test_ambiguous_or_unhandled_statements_are_not_dropped(self):
        for extra in (b'SG_ Extra : 8|8@1+ (1,0) [0|255] "count" Observer\n',
                      b'BA_ "GenSigStartValue" SG_ 256 BenchCount 10;\n'):
            with self.subTest(extra=extra), self.assertRaisesRegex(ValueError, "DBC statement"):
                bad = self.raw + extra
                migrate(bad, digest(bad))

    def test_cli_writes_no_plan_for_a_mismatched_pin(self):
        args = [sys.executable, TOOLS / "dbc_count_migration.py", FIXTURE]
        refused = subprocess.run([*args, "0" * 64], capture_output=True, text=True)
        self.assertEqual(refused.returncode, 2)
        self.assertEqual(refused.stdout, "")
        result = subprocess.run([*args, digest(self.raw)], capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(result.stdout)["source_sha256"], digest(self.raw))


if __name__ == "__main__":
    unittest.main()
