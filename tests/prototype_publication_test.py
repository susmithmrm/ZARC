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
from verify_publication import Page, PublicationError, validate_page_branding, validate_prototype_tables, validate_sponsorship_budget, validate_current_project_footer
from verify_documentation import DocumentationError, scan_repository_hygiene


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



class SponsorshipPublicationTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.page = self.root / "site/partnerships.html"
        self.page.parent.mkdir()
        shutil.copyfile(ROOT / "site/partnerships.html", self.page)

    def test_approved_funding_proposal(self):
        validate_sponsorship_budget(self.root)

    def test_changed_compensation_is_rejected(self):
        body = self.page.read_text(encoding="utf-8").replace("€84,000", "€85,000", 1)
        self.page.write_text(body, encoding="utf-8")
        with self.assertRaisesRegex(PublicationError, "sponsorship budget"):
            validate_sponsorship_budget(self.root)

    def test_missing_disclosure_is_rejected(self):
        body = self.page.read_text(encoding="utf-8").replace("not secured income", "secured income", 1)
        self.page.write_text(body, encoding="utf-8")
        with self.assertRaisesRegex(PublicationError, "sponsorship disclosure"):
            validate_sponsorship_budget(self.root)


class CurrentProjectFooterTests(unittest.TestCase):
    def test_all_current_public_pages(self):
        for path in sorted((ROOT / "site").glob("*.html")):
            with self.subTest(path=path):
                validate_current_project_footer(path, path.read_text(encoding="utf-8"))

    def test_incorrect_current_owner_is_rejected(self):
        path = ROOT / "site/index.html"
        body = path.read_text(encoding="utf-8").replace(
            "Founder, project owner and maintainer: Drisya Chandrika Surendran",
            "Founder, project owner and maintainer: Incorrect owner")
        with self.assertRaisesRegex(PublicationError, "current project owner"):
            validate_current_project_footer(path, body)


class PublicationBrandingTests(unittest.TestCase):
    def validate(self, title, description=None, extra_head="", body=""):
        name = "Zephyr Automotive Real-Time Control"
        if description is None:
            description = f'<meta name="description" content="ZARC ({name}): fixture">'
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "index.html"
            html = (f"<html><head>{title}{description}{extra_head}</head><body>"
                    f"<small>{name}</small>{body}<small>{name}</small></body></html>")
            path.write_text(html, encoding="utf-8")
            validate_page_branding(path, Page(path), html)

    def test_svg_title_does_not_count_as_page_title(self):
        self.validate("<title>ZARC — Zephyr Automotive Real-Time Control</title>",
                      body="<svg><title>Accessible diagram</title></svg>")

    def test_svg_cannot_replace_missing_page_title(self):
        with self.assertRaisesRegex(PublicationError, "missing from title"):
            self.validate("", body="<svg><title>ZARC — Zephyr Automotive Real-Time Control</title></svg>")

    def test_duplicate_or_wrong_page_title_is_rejected(self):
        for title in ("<title>Wrong name</title>",
                      "<title>ZARC — Zephyr Automotive Real-Time Control</title><title>Other</title>"):
            with self.subTest(title=title), self.assertRaisesRegex(PublicationError, "missing from title"):
                self.validate(title)

    def test_body_description_cannot_replace_head_metadata(self):
        with self.assertRaisesRegex(PublicationError, "missing from description"):
            self.validate("<title>ZARC — Zephyr Automotive Real-Time Control</title>",
                          description="", body='<meta name="description" content="ZARC (Zephyr Automotive Real-Time Control)">')

    def test_duplicate_head_description_is_rejected(self):
        with self.assertRaisesRegex(PublicationError, "missing from description"):
            self.validate("<title>ZARC — Zephyr Automotive Real-Time Control</title>",
                          extra_head='<meta name="description" content="Duplicate">')


class RepositoryHygieneTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def put(self, path, text):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        return path

    def test_inventory_and_duplicate_reporting(self):
        files = [self.put("a.txt", "same\n"), self.put("b.txt", "same\n")]
        result = scan_repository_hygiene(self.root, files)
        self.assertEqual(result["tracked_files"], 2)
        self.assertEqual(result["lines"], 2)
        self.assertEqual(result["duplicate_groups"], [["a.txt", "b.txt"]])

    def test_rejects_old_navigation_but_retains_historical_provenance(self):
        url = "https://github.com/" + "susmithmrm" + "/ZARC/releases"
        historical = self.put("docs/realization/LOGICAL-BASELINE.md", url)
        self.assertEqual(scan_repository_hygiene(self.root, [historical])["historical_links"], 1)
        active = self.put("README.md", url)
        with self.assertRaisesRegex(DocumentationError, "obsolete repository URL"):
            scan_repository_hygiene(self.root, [active])

    def test_rejects_conflict_and_backup(self):
        conflict = self.put("source.c", "<" * 7 + " HEAD\n")
        with self.assertRaisesRegex(DocumentationError, "merge conflict marker"):
            scan_repository_hygiene(self.root, [conflict])
        backup = self.put("source.c.bak", "backup\n")
        with self.assertRaisesRegex(DocumentationError, "tracked backup"):
            scan_repository_hygiene(self.root, [backup])

    def test_case_collision_is_rejected(self):
        files = [self.put("A.txt", "a"), self.put("a.txt", "b")]
        with self.assertRaisesRegex(DocumentationError, "duplicate case-insensitive"):
            scan_repository_hygiene(self.root, files)


if __name__ == "__main__":
    unittest.main()
