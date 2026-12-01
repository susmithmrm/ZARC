# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import copy
import csv
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import m03_gap_inventory as gaps
from verify_evidence import BASELINE_FIELDS, TRACE_FIELDS


def encode(rows, fields):
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode("utf-8")


class GapInventoryTests(unittest.TestCase):
    def fixture(self):
        baseline = []
        trace = []
        reviews = []
        for rid, code, tests in (("R1", "src/a.c", "tests/a.c"), ("R2", "", "")):
            baseline.append(dict(zip(BASELINE_FIELDS, [
                rid, "OBJ", "ALL", "fixture", "Z01", "T-" + rid, "Test",
                "fixture acceptance", "G1", "Core", "BASELINED", "NOT RUN"])))
            trace.append(dict(zip(TRACE_FIELDS, [
                rid, "Z01", "T-" + rid, "Test", "fixture acceptance",
                code, tests, "OPEN", "unaccepted fixture"])))
            reviews.append({"requirement": rid, "scope_proposal": "CONFIGURATION",
                            "portfolio_nonwaivable": False,
                            "verification_reference": {"id": "T-" + rid}})
        catalog = {"components": [{"id": "C1", "requirements": ["R1", "R2"],
                                    "design_review": reviews}]}
        architecture = {"admission_gates": [{"id": "A1", "status": "BLOCKED",
                         "responsible_role": "Core", "closure_evidence": "fixture"}],
                        "open_deltas": [{"id": "D1", "status": "OPEN", "components": ["C1"],
                         "gates": ["A1"], "owner_role": "Core", "disposition": "fixture"}]}
        return baseline, trace, catalog, architecture

    def snapshots(self, fixture):
        baseline, trace, catalog, architecture = fixture
        return {"baseline": encode(baseline, BASELINE_FIELDS),
                "trace": encode(trace, TRACE_FIELDS),
                "catalog": json.dumps(catalog).encode(),
                "architecture": json.dumps(architecture).encode()}

    def build(self, fixture):
        return gaps.build("a" * 40, self.snapshots(fixture), {"src/a.c", "tests/a.c"})

    def test_inventory_preserves_missing_and_unaccepted_records(self):
        report = self.build(self.fixture())
        self.assertEqual(report["mapping_counts"], {"CANDIDATE_BOTH": 1, "UNMAPPED": 1})
        self.assertEqual(report["by_owner_role"]["Core"], report["mapping_counts"])
        self.assertEqual(report["status"], "GAP_INVENTORY_NOT_ADMITTED")
        self.assertTrue(all(r["canonical_verdict"] == "NOT RUN" for r in report["records"]))
        self.assertEqual(report["records"][1]["component_related_admission_gates"], ["A1"])

    def test_invalid_inputs_are_rejected(self):
        for mutate in (
            lambda b,t,c,a: t.pop(),
            lambda b,t,c,a: t.append(copy.deepcopy(t[0])),
            lambda b,t,c,a: t[0].update(Acceptance="changed"),
            lambda b,t,c,a: t[0].update(Candidate_tests="tests/missing.c"),
            lambda b,t,c,a: t[0].update(Status="PASS"),
            lambda b,t,c,a: c["components"][0]["requirements"].pop(),
            lambda b,t,c,a: a["open_deltas"][0].update(gates=["unknown"]),
        ):
            fixture = self.fixture()
            mutate(*fixture)
            with self.assertRaises(ValueError):
                self.build(fixture)

    def test_committed_inputs_ignore_dirty_worktree(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            git = lambda *args: gaps.git_output(root, *args, text=True).strip()
            git("init", "-q")
            for key, data in self.snapshots(self.fixture()).items():
                path = root / gaps.INPUTS[key]
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
            for name in ("src/a.c", "tests/a.c"):
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("fixture\n", encoding="utf-8")
            git("add", "--all")
            git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                "-c", "commit.gpgsign=false", "commit", "-qm", "fixture")
            commit = git("rev-parse", "HEAD")
            before = gaps.inventory(root, commit)
            (root / gaps.INPUTS["trace"]).write_text("dirty", encoding="utf-8")
            self.assertEqual(gaps.inventory(root, commit), before)

    def test_repository_has_complete_candidate_gap_inventory(self):
        report = gaps.inventory(ROOT, "HEAD")
        self.assertEqual(len(report["records"]), report["requirements"])
        self.assertEqual(sum(report["mapping_counts"].values()), report["requirements"])
        self.assertEqual(len({r["requirement"] for r in report["records"]}), report["requirements"])
        self.assertEqual(report["status"], "GAP_INVENTORY_NOT_ADMITTED")


if __name__ == "__main__":
    unittest.main()
