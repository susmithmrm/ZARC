# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from thermal_api_migration import commands, header_gate, symbols


class ThermalMigrationTests(unittest.TestCase):
    def test_requires_exact_selected_public_header(self):
        header_gate(b"int example(void);", b"int example(void);")
        with self.assertRaisesRegex(ValueError, "API_SOURCE_CHANGED_REVIEW_REQUIRED"):
            header_gate(b"int example(void);", b"void example(void);")
        with self.assertRaisesRegex(ValueError, "API_SOURCE_CHANGED_REVIEW_REQUIRED"):
            header_gate(b"int example(void);", b"int example(void);\n/* review even commentary */")

    def test_accepts_exact_public_symbol_set(self):
        nm = b"\ncontrol.o:\n0000000000000010 T zarc_thermal_init\n0000000000000020 T zarc_thermal_step\n"
        with patch("thermal_api_migration.run", return_value=nm):
            self.assertEqual(symbols(Path("synthetic")), ["zarc_thermal_init", "zarc_thermal_step"])
        with patch("thermal_api_migration.run", return_value=nm + b"0000000000000030 T accidental\n"):
            with self.assertRaisesRegex(ValueError, "symbol"):
                symbols(Path("synthetic"))

    def test_selected_c_flags_are_applied_to_old_and_new_inputs(self):
        old = commands("gcc", Path("legacy/record.c"), Path("original.o"), Path("legacy/include"))
        new = commands("gcc", Path("legacy/record.c"), Path("candidate.o"), Path("current/include"))
        self.assertEqual(old[:old.index("-I")], new[:new.index("-I")])
        self.assertIn("-std=c17", old)
        self.assertIn("legacy/record.c", new)
        self.assertIn("current/include", new)


if __name__ == "__main__":
    unittest.main()
