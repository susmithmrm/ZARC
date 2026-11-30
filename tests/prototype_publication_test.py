# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Check that the public prototype cannot silently drift from the canonical inputs."""
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs"))
from verify_publication import PublicationError, validate_prototype_tables


class PrototypePublicationTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        for relative in (
            "site/prototype.html",
            "docs/architecture/12-Requirements-Verification.csv",
            "docs/architecture/24-Reference-Prototype-BOM.csv",
        ):
            target = self.root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / relative, target)
        self.page = self.root / "site/prototype.html"

    def edit_row(self, pattern, replacement):
        original = self.page.read_text(encoding="utf-8")
        modified, count = re.subn(pattern, replacement, original, count=1)
        self.assertEqual(count, 1)
        self.assertNotEqual(modified, original)
        self.page.write_text(modified, encoding="utf-8")

    def test_exact_canonical_rows(self):
        counts = validate_prototype_tables(self.root)
        self.assertEqual(counts, {"requirements": 267, "bom": 36})

    def test_missing_requirement(self):
        self.edit_row(r"<tr><th scope=\"row\">ZARC-[^<]+</th>.*?</tr>", "")
        with self.assertRaisesRegex(PublicationError, "prototype requirements"):
            validate_prototype_tables(self.root)

    def test_changed_requirement_statement(self):
        self.edit_row(r"(<tr><th scope=\"row\">ZARC-[^<]+</th><td>)[^<]+",
                      r"\g<1>Unreviewed replacement")
        with self.assertRaisesRegex(PublicationError, "prototype requirements"):
            validate_prototype_tables(self.root)

    def test_duplicate_bom_row(self):
        self.edit_row(r"(<tr><th scope=\"row\">B\d{2} · [^<]+</th>.*?</tr>)",
                      r"\g<1>\g<1>")
        with self.assertRaisesRegex(PublicationError, "prototype BOM"):
            validate_prototype_tables(self.root)

    def test_changed_bom_cost(self):
        self.edit_row(r"(<tr><th scope=\"row\">B\d{2} · [^<]+</th><td>)[^<]+",
                      r"\g<1>1 × €0 = €0")
        with self.assertRaisesRegex(PublicationError, "prototype BOM"):
            validate_prototype_tables(self.root)


if __name__ == "__main__":
    unittest.main()
