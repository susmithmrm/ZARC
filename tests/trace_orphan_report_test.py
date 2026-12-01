# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from trace_orphan_report import build_report


def fixture():
    requirements = [{"ID": "ZARC-TEST-001"}, {"ID": "ZARC-TEST-002"}]
    allocations = [
        {"Requirement": "ZARC-TEST-001", "Implementation unit": "C01 — first component"},
        {"Requirement": "ZARC-TEST-002", "Implementation unit": "C02 — second component"},
    ]
    trace = [
        {
            "Requirement": "ZARC-TEST-001",
            "Candidate_code": "src/first.c",
            "Candidate_tests": "tests/first_test.py",
            "Status": "OPEN",
        },
        {
            "Requirement": "ZARC-TEST-002",
            "Candidate_code": "",
            "Candidate_tests": "",
            "Status": "OPEN",
        },
    ]
    catalog = {
        "status": "PROPOSED_FOR_REVIEW",
        "components": [
            {
                "id": "C01",
                "requirements": ["ZARC-TEST-001"],
                "candidate_paths": ["src/first.c", "tests/first_test.py"],
            },
            {
                "id": "C02",
                "requirements": ["ZARC-TEST-002"],
                "candidate_paths": ["src/second.c", "tests/second_test.py"],
            },
        ],
    }
    return requirements, allocations, trace, catalog


class TraceOrphanReportTests(unittest.TestCase):
    def make_report(self, values=None):
        return build_report(*(values or fixture()))

    def test_reverse_path_index_and_unmapped_rows_are_advisory(self):
        report = self.make_report()
        self.assertEqual(report["scope"], "ADVISORY_ONLY_NOT_ACCEPTANCE_EVIDENCE")
        self.assertEqual(report["counts"]["candidate_paths"], 2)
        self.assertEqual(report["counts"]["unmapped_requirement_sides"], 2)
        self.assertEqual(
            report["unreferenced_proposed_component_paths"],
            [
                {"component": "C02", "path": "src/second.c"},
                {"component": "C02", "path": "tests/second_test.py"},
            ],
        )
        self.assertEqual(
            [item["requirements"] for item in report["path_coverage"]],
            [["ZARC-TEST-001"], ["ZARC-TEST-001"]],
        )
        self.assertTrue(all(item["classification"] == "UNCERTAIN" for item in report["findings"]))


    def test_cli_writes_parseable_json_with_a_trailing_newline(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs/architecture/realization").mkdir(parents=True)
            (root / "docs/realization").mkdir(parents=True)
            requirements, allocations, trace, catalog = fixture()
            sources = {
                "docs/architecture/12-Requirements-Verification.csv": requirements,
                "docs/architecture/realization/17-Development-Allocation.csv": allocations,
                "docs/REQUIREMENT-TRACE.csv": trace,
            }
            for relative, rows in sources.items():
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("w", encoding="utf-8", newline="") as stream:
                    writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
                    writer.writeheader()
                    writer.writerows(rows)
            (root / "docs/realization/component-catalog.json").write_text(
                json.dumps(catalog), encoding="utf-8"
            )
            output = root / "report.json"
            result = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "tools/trace_orphan_report.py"),
                    "--root",
                    str(root),
                    "--out",
                    str(output),
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            rendered = output.read_text(encoding="utf-8")
            self.assertTrue(rendered.endswith("\\n"))
            report = json.loads(rendered)
            self.assertEqual(report["scope"], "ADVISORY_ONLY_NOT_ACCEPTANCE_EVIDENCE")
            self.assertEqual(report["counts"]["requirements"], 2)

    def test_link_to_another_component_is_flagged_uncertain(self):
        values = list(fixture())
        values[2][0]["Candidate_code"] = "src/second.c"
        report = self.make_report(values)
        findings = [item for item in report["findings"] if item["code"] == "LINK_COMPONENT_UNCONFIRMED"]
        self.assertEqual(
            [(item["requirement"], item["path"], item["classification"]) for item in findings],
            [("ZARC-TEST-001", "src/second.c", "UNCERTAIN")],
        )

    def test_allocation_catalog_disagreement_does_not_promote_status(self):
        values = list(fixture())
        values[3]["components"][0]["requirements"] = []
        values[3]["components"][1]["requirements"].append("ZARC-TEST-001")
        report = self.make_report(values)
        disagreements = [
            item for item in report["findings"]
            if item["code"] == "ALLOCATION_COMPONENT_UNCONFIRMED"
            and item.get("requirement") == "ZARC-TEST-001"
        ]
        self.assertEqual(len(disagreements), 1)
        self.assertEqual(disagreements[0]["classification"], "UNCERTAIN")
        self.assertEqual([row["Status"] for row in values[2]], ["OPEN", "OPEN"])
        self.assertEqual(report["scope"], "ADVISORY_ONLY_NOT_ACCEPTANCE_EVIDENCE")


if __name__ == "__main__":
    unittest.main()
