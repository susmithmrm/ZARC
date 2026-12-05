"""Regression tests for PDF normative text comparison."""
# SPDX-License-Identifier: MIT
import unittest

from tools.verify_publications import pdf_record_errors


class PublicationTests(unittest.TestCase):
    def records(self):
        row = {"ID": "ZARC-TEST-001", "Scope": "H0", "Gate": "H0", "Owner": "Quality Owner",
               "Profile": "Core", "Applicability": "ALL", "Claim_scope": "Core",
               "Requirement": "The input shall be bounded.", "Acceptance": "Reject 101.",
               "Verification_method": "Test", "Stakeholder_needs": "N01;N02"}
        clause = {"Clause_ID": "ZARC-TEST-001.1", "Parent_ID": row["ID"], "Scope": "H1",
                  "Requirement": "Verify independently.", "Acceptance": "Record verdict."}
        text = """ZARC-TEST-001
Allocation H0 · H0 · Quality Owner · Core
Applicability ALL. Claim scope: Core.
Requirement The input shall be
bounded.
Pre-freeze review | Page 2
\fZARC 5.0.0 | Software Requirements Specification
Acceptance Reject 101.
ZARC-TEST-001.1 · H1 Verify independently.
Clause acceptance Record verdict.
Verification Test
Stakeholder need N01 · N02
"""
        return text, [row], [clause]

    def test_wrapped_text_and_page_break(self):
        self.assertEqual(pdf_record_errors(*self.records()), [])

    def test_changed_bound_is_rejected(self):
        text, rows, clauses = self.records()
        self.assertTrue(pdf_record_errors(text.replace("101", "100"), rows, clauses))

    def test_changed_clause_is_rejected(self):
        text, rows, clauses = self.records()
        self.assertTrue(pdf_record_errors(text.replace("Record verdict.", "Accept automatically."), rows, clauses))

    def test_missing_heading_is_rejected(self):
        text, rows, clauses = self.records()
        self.assertTrue(pdf_record_errors(text.replace("ZARC-TEST-001\n", ""), rows, clauses))
