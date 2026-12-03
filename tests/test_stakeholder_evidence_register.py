# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import contextlib
import csv
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from stakeholder_evidence_register import TABLES, build_register, main

REVISION = "a" * 40
GROUP, NEED, SOURCE = TABLES
G = ["Test Group", "Region A;Region B", "agriculture;assurance", "E1",
     "PUBLIC_BENCHMARK", "N1", "Independent pilot unassigned."]
OPEN = ["Test Open", "Region C", "service", "", "UNASSESSED", "", "Pilot unavailable."]
N = ["N1", "Test Need", "supplier", "E2", "ENGINEERING_HYPOTHESIS", "Test goal."]
S = [["E1", "Example supplier, 2025-01-30", "https://example.com/a", "BENCHMARK", "Not independent."],
     ["E2", "Example survey", "https://example.com/b", "SURVEY", "Population uncertain."]]


def encode(name, rows):
    stream = io.StringIO()
    writer = csv.writer(stream)
    writer.writerow(TABLES[name])
    writer.writerows(rows)
    return stream.getvalue().encode()


def inputs(groups=None, needs=None, sources=None):
    return {GROUP: encode(GROUP, groups if groups is not None else [G, OPEN]),
            NEED: encode(NEED, needs if needs is not None else [N]),
            SOURCE: encode(SOURCE, sources if sources is not None else S)}


class Register(unittest.TestCase):
    def test_scoped_trace_and_unknowns(self):
        r = build_register(inputs(), REVISION)
        self.assertEqual(r["revision"], REVISION)
        self.assertEqual(len(r["input_sha256"]), 3)
        g, gap = r["entries"]
        self.assertEqual(g["source_basis"], ["BENCHMARK_INFERENCE"])
        self.assertEqual(g["explicit_sector_labels"], ["agriculture"])
        self.assertEqual(g["sources"][0]["source_date"], "2025-01-30")
        self.assertEqual(g["linked_needs"][0]["evidence_kind"], "ENGINEERING_HYPOTHESIS")
        self.assertEqual(g["linked_needs"][0]["source_ids"], ["E2"])
        self.assertEqual(g["partner_confirmation"], "OPEN")
        self.assertEqual(g["external_responsibility"], "UNALLOCATED")
        self.assertEqual(gap["source_basis"], ["UNAVAILABLE"])
        self.assertFalse(gap["sources"])

    def test_refuses_bad_trace_and_promotion(self):
        for row in ([*G[:3], "E9", *G[4:]], [*G[:4], "PARTNER_CONFIRMED", *G[5:]],
                    [*G[:4], "UNASSESSED", *G[5:]], [*G[:5], "N9", G[6]]):
            with self.subTest(row=row), self.assertRaises(ValueError):
                build_register(inputs(groups=[row]), REVISION)
        with self.assertRaises(ValueError):
            build_register(inputs(groups=[G, G]), REVISION)

    def test_absent_date_never_inferred(self):
        g = [*G[:3], "E2", *G[4:]]
        self.assertIsNone(build_register(inputs(groups=[g]), REVISION)["entries"][0]["sources"][0]["source_date"])

    def test_cli_reads_one_exact_revision(self):
        data = inputs()
        calls = []
        def check(argv, text=False):
            calls.append(argv[-1])
            return REVISION + "\n" if text else data[argv[-1].split("/")[-1]]
        with patch("stakeholder_evidence_register.subprocess.check_output", side_effect=check), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            main()
        self.assertEqual(json.loads(out.getvalue())["entries"][0]["group"], "Test Group")
        self.assertEqual(calls, ["HEAD", *[f"{REVISION}:docs/requirements-v2/{name}" for name in TABLES]])


if __name__ == "__main__":
    unittest.main()
