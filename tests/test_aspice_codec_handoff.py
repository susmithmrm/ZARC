# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from aspice_codec_handoff import HISTORICAL, PRODUCTS, git_blob_id, verified_index


class HandoffTest(unittest.TestCase):
    def test_exact_input_does_not_assert_independence_or_rating(self):
        raw = b"example work product"
        planned = {"WP-FIXTURE": {"path": "docs/fake.md", "blob": git_blob_id(raw), "purpose": "test fixture"}}
        with patch("aspice_codec_handoff.PRODUCTS", planned):
            report = verified_index(lambda _: raw)
        self.assertEqual(report["work_products"]["WP-FIXTURE"]["bytes"], len(raw))
        self.assertEqual(report["a03_independent_restoration"], "OPEN")
        self.assertEqual(report["a04_independent_assessment"], "OPEN")
        self.assertIsNone(report["reviewer"])
        self.assertIsNone(report["rating"])

    def test_corrupted_payload_is_refused(self):
        planned = {"WP-FIXTURE": {"path": "docs/fake.md", "blob": git_blob_id(b"correct"), "purpose": "test fixture"}}
        with patch("aspice_codec_handoff.PRODUCTS", planned), self.assertRaisesRegex(ValueError, "blob mismatch"):
            verified_index(lambda _: b"changed")

    def test_work_product_paths_are_unique_and_ci_revisions_distinct(self):
        self.assertEqual(len(PRODUCTS), len({item["path"] for item in PRODUCTS.values()}))
        self.assertEqual(len(HISTORICAL), len({item["checkout"] for item in HISTORICAL.values()}))
        self.assertNotIn("WP-A03-RESTORED", PRODUCTS)


if __name__ == "__main__":
    unittest.main()
