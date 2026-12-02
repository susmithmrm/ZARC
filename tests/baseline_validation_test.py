# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import copy
import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs"))
import verify_baseline as gate


class BaselineValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = gate.read_csv(
            ROOT / "docs/architecture/12-Requirements-Verification.csv", gate.REQUIREMENT_FIELDS, "ID")
        cls.manifest = gate.load_json(ROOT / "docs/architecture/BASELINE.json")
        cls.result = gate.validate(ROOT)

    def validate_manifest(self, mutate):
        manifest = copy.deepcopy(self.manifest)
        mutate(manifest)
        return gate.validate_manifest(ROOT, manifest, 267, 101, 26, 267)

    def test_complete_baseline_is_synchronized(self):
        self.assertEqual(self.result, {
            "requirements": 267, "allocations": 267, "open_traces": 267, "findings": 5,
            "applicability_expressions": 101, "diagrams": 26, "controlled_files": 54,
            "initial_snapshot_files": 4,
        })
        self.assertEqual(self.manifest["decision"], "FROZEN_FOR_INTERNAL_DEVELOPMENT")
        self.assertEqual(self.manifest["external_admission"], "OPEN")

    def test_candidate_canonical_cannot_use_predecessor_identity(self):
        baseline = dict(self.manifest, baseline=gate.BASELINE_TAG)
        with self.assertRaisesRegex(ValueError, "canonical requirements differ from approved scope"):
            gate.validate_canonical_identity(ROOT, baseline)

    def test_live_candidate_links_do_not_promote_acceptance(self):
        row = {"Requirement": "ZARC-SYS-001", "Status": "OPEN",
               "Open_evidence": "Physical evidence pending",
               "Candidate_code": "src/controller.c",
               "Candidate_tests": "tests/autonomy_tests.c"}
        gate.validate_live_trace_row(ROOT, row)
        for changes in ({"Status": "PASS"}, {"Open_evidence": ""},
                        {"Candidate_code": "../outside"},
                        {"Candidate_code": "src/controller.c;src/controller.c"},
                        {"Candidate_tests": "tests/not-a-real-file.c"},
                        {"Candidate_tests": "tests/autonomy_tests.c;"},
                        {"Candidate_code": "C:/outside.c"}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                gate.validate_live_trace_row(ROOT, dict(row, **changes))

    def test_unknown_objective_is_rejected(self):
        rows = copy.deepcopy(self.rows)
        rows[0]["Parent"] = "OBJ-UNKNOWN"
        with self.assertRaisesRegex(ValueError, "objective/ID mismatch"):
            gate.validate_requirement_rows(rows)

    def test_wrong_area_objective_is_rejected(self):
        rows = copy.deepcopy(self.rows)
        rows[0]["Parent"] = "OBJ-ASR"
        with self.assertRaisesRegex(ValueError, "objective/ID mismatch"):
            gate.validate_requirement_rows(rows)

    def test_unknown_gate_is_rejected(self):
        rows = copy.deepcopy(self.rows)
        rows[0]["Gate"] = "G9"
        with self.assertRaisesRegex(ValueError, "unknown gate"):
            gate.validate_requirement_rows(rows)

    def test_acceptance_evidence_promotion_is_rejected(self):
        for field, value in (("Evidence", "PASS"), ("Status", "ACCEPTED")):
            with self.subTest(field=field):
                rows = copy.deepcopy(self.rows)
                rows[0][field] = value
                with self.assertRaisesRegex(ValueError, "canonical"):
                    gate.validate_requirement_rows(rows)

    def test_requirement_shape_and_uniqueness_are_enforced(self):
        mutations = (
            (lambda rows: rows[0].update(ID="ZARC-SYS-1"), "requirement identifier vocabulary"),
            (lambda rows: rows[0].update(Requirement="No enforceable criterion"), "lacks shall"),
            (lambda rows: rows[1].update(Requirement=rows[0]["Requirement"]), "duplicate requirement statement"),
            (lambda rows: rows[1].update(ID=rows[0]["ID"]), "duplicate CSV key"),
        )
        for mutate, message in mutations:
            with self.subTest(message=message):
                rows = copy.deepcopy(self.rows)
                mutate(rows)
                with self.assertRaisesRegex(ValueError, message):
                    gate.validate_requirement_rows(rows)

    def test_manifest_metadata_cannot_be_promoted(self):
        mutations = (
            (lambda manifest: manifest.update(decision="APPROVED"), "baseline metadata: decision"),
            (lambda manifest: manifest.update(external_admission="CLOSED"), "baseline metadata: external_admission"),
            (lambda manifest: manifest.update(requirements=266), "baseline metadata: requirements"),
            (lambda manifest: manifest.update(schema=True), "baseline metadata: schema"),
            (lambda manifest: manifest.update(extra="value"), "unknown fields"),
        )
        for mutate, message in mutations:
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    self.validate_manifest(mutate)

    def test_controlled_identity_and_paths_are_enforced(self):
        mutations = (
            (lambda manifest: manifest["controlled_files"][0].update(git_blob_sha="0" * 40), "controlled file changed"),
            (lambda manifest: manifest["controlled_files"][0].update(path="../README.md"), "path escapes"),
            (lambda manifest: manifest["controlled_files"].append(copy.deepcopy(manifest["controlled_files"][0])),
             "unknown or duplicate controlled file"),
            (lambda manifest: manifest["controlled_files"].pop(), "controlled file set differs"),
        )
        for mutate, message in mutations:
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    self.validate_manifest(mutate)

    def test_frozen_snapshot_cannot_be_rewritten(self):
        mutations = (
            (lambda manifest: manifest["initial_snapshot"][0].update(git_blob_sha="0" * 40),
             "differs from frozen tag"),
            (lambda manifest: manifest["initial_snapshot"].append(copy.deepcopy(manifest["initial_snapshot"][0])),
             "unknown or duplicate initial snapshot"),
            (lambda manifest: manifest["initial_snapshot"].pop(), "initial snapshot set"),
        )
        for mutate, message in mutations:
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    self.validate_manifest(mutate)

    def test_strict_json_rejects_duplicates_and_nonfinite_numbers(self):
        for text, message in (
            ('{"schema": 1, "schema": 1}', "duplicate JSON field"),
            ('{"schema": NaN}', "nonfinite JSON number"),
            ('{"schema": Infinity}', "nonfinite JSON number"),
            ('{"schema": -Infinity}', "nonfinite JSON number"),
            ('{"schema":', "invalid JSON"),
        ):
            with self.subTest(text=text), tempfile.TemporaryDirectory() as temp:
                path = Path(temp) / "record.json"
                path.write_text(text, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, message):
                    gate.load_json(path)

    def test_csv_schema_and_row_width_are_enforced(self):
        for text, message in (
            ('"ID","Parent"\n"ZARC-SYS-001","OBJ-SYS"\n', "CSV schema"),
            (','.join('"' + field + '"' for field in gate.REQUIREMENT_FIELDS) +
             '\n"ZARC-SYS-001","OBJ-SYS"\n', "CSV row width"),
        ):
            with self.subTest(text=text), tempfile.TemporaryDirectory() as temp:
                path = Path(temp) / "register.csv"
                path.write_text(text, encoding="utf-8", newline="")
                with self.assertRaisesRegex(ValueError, message):
                    gate.read_csv(path, gate.REQUIREMENT_FIELDS, "ID")

    def test_paths_are_canonical_and_root_contained(self):
        for value in ("/etc/passwd", "../outside", "docs/../README.md", "docs\\README.md", "./README.md", ""):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "path"):
                    gate.safe_path(ROOT, value)
        self.assertEqual(gate.safe_path(ROOT, "README.md"), (ROOT / "README.md").resolve())

    def test_import_has_no_validation_side_effects(self):
        result = subprocess.run(
            [sys.executable, "-O", "-c",
             "import sys; sys.path.insert(0, 'docs'); import verify_baseline"],
            cwd=ROOT, text=True, capture_output=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "")

    def test_configuration_json_uses_the_same_strict_loader(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "CMakePresets.json").write_text('{"schema": 1, "schema": 1}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate JSON field"):
                gate.validate_configuration_json(root)


if __name__ == "__main__":
    unittest.main(verbosity=2)
