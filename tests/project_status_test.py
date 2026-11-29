import csv
from contextlib import redirect_stderr
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from project_status import (_configuration_status, _junit_status, build_report,
                            build_support_matrix, main as status_main, markdown)


class ProjectStatusTests(unittest.TestCase):
    def test_report_includes_gaps_tests_and_candidate_only_targets(self):
        report = build_report(ROOT)
        manifest = json.loads((ROOT / "docs/architecture/BASELINE.json").read_text(encoding="utf-8"))
        with (ROOT / manifest["canonical_register"]).open(encoding="utf-8", newline="") as stream:
            canonical = list(csv.DictReader(stream))
        expected_ids = {row["ID"] for row in canonical}
        self.assertEqual(len(canonical), manifest["requirements"])
        self.assertEqual(len(expected_ids), len(canonical))
        self.assertEqual(report["requirements"]["total"], manifest["requirements"])
        self.assertEqual(len(report["requirements"]["records"]), manifest["requirements"])
        self.assertEqual({row["id"] for row in report["requirements"]["records"]}, expected_ids)
        self.assertGreater(len(report["missing_evidence"]), 0)
        self.assertEqual(report["tests"]["state"], "NOT_RUN")
        self.assertEqual(report["configurations"]["production_supported"], [])
        self.assertTrue(all(x["status"] == "CANDIDATE"
                            for x in report["configurations"]["records"]))
        self.assertIn("not product approval", report["report_scope"])
        self.assertIn("Missing evidence", markdown(report))

    def test_junit_pass_fail_and_skip_boundary(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "results.xml"
            path.write_text("""<testsuites tests='3' failures='1'>
              <testsuite><testcase classname='suite' name='ok'/>
              <testcase classname='suite' name='bad'><failure message='broken'/></testcase>
              <testcase classname='suite' name='skip'><skipped/></testcase></testsuite>
              </testsuites>""", encoding="utf-8")
            result = _junit_status(path)
        self.assertEqual((result["total"], result["passed"], result["failed"], result["skipped"]),
                         (3, 1, 1, 1))
        self.assertEqual(result["failures"][0]["test"], "suite.bad")
        self.assertEqual(result["failures"][0]["message"], "broken")

    def test_junit_reads_bounded_shared_snapshot(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "results.xml"
            with mock.patch("project_status.read_bytes",
                            return_value=b"<testsuites><testcase name='ok'/></testsuites>") as reader:
                result = _junit_status(path)
            reader.assert_called_once_with(path)
        self.assertEqual((result["state"], result["passed"]), ("RECORDED", 1))

    def test_empty_or_missing_results_never_look_passed(self):
        self.assertEqual(_junit_status(None)["state"], "NOT_RUN")
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "empty.xml"
            path.write_text("<testsuites><testsuite/></testsuites>", encoding="utf-8")
            self.assertEqual(_junit_status(path)["total"], 0)

    def test_invalid_manifest_is_not_reported_as_supported(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            directory = root / "config/targets"
            directory.mkdir(parents=True)
            (directory / "bad.json").write_text(json.dumps({"maturity": "SUPPORTED"}), encoding="utf-8")
            records, errors = _configuration_status(root)
        self.assertEqual(records[0]["status"], "NOT_SUPPORTED")
        self.assertFalse(records[0]["manifest_valid"])
        self.assertTrue(errors)

    def test_public_matrix_uses_only_candidate_target_records(self):
        matrix = build_support_matrix(ROOT)
        self.assertEqual(matrix["production_supported"], [])
        self.assertEqual(len(matrix["records"]), 4)
        self.assertTrue(all(row["status"] == "CANDIDATE" for row in matrix["records"]))
        self.assertTrue(all(row["manifest"].startswith("config/targets/") for row in matrix["records"]))
        self.assertIn("no production target is supported", matrix["scope"])

    def test_invalid_target_cannot_enter_public_matrix(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            directory = root / "config/targets"
            directory.mkdir(parents=True)
            (directory / "bad.json").write_text(json.dumps({"maturity": "SUPPORTED"}), encoding="utf-8")
            with self.assertRaises(ValueError):
                build_support_matrix(root)

    def test_cli_rejects_strict_json_failures_without_replacing_matrix(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for relative in ("docs/architecture/12-Requirements-Verification.csv",
                             "docs/REQUIREMENT-TRACE.csv"):
                destination = root / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / relative, destination)
            directory = root / "config/targets"
            directory.mkdir(parents=True)
            manifest = directory / "bad.json"
            output = root / "matrix.json"
            output.write_bytes(b"previous")
            cases = (
                ('{"maturity":"CANDIDATE","maturity":"CANDIDATE"}', "duplicate JSON field"),
                ('{"maturity":"CANDIDATE","extension_note":NaN}', "nonfinite JSON number"),
            )
            for raw, message in cases:
                with self.subTest(message=message):
                    manifest.write_text(raw, encoding="utf-8")
                    result = subprocess.run(
                        [sys.executable, str(ROOT / "tools/project_status.py"),
                         "--root", str(root), "--support-matrix-out", str(output)],
                        capture_output=True, text=True, check=False, timeout=30)
                    self.assertEqual(result.returncode, 2, result.stderr)
                    self.assertIn(message, result.stderr)
                    self.assertEqual(output.read_bytes(), b"previous")

    def test_atomic_output_failure_preserves_previous_report(self):
        with tempfile.TemporaryDirectory() as d:
            output = Path(d) / "status.json"
            output.write_bytes(b"previous")
            errors = io.StringIO()
            with mock.patch("evidence_io.os.replace", side_effect=OSError("replace failed")), \
                    redirect_stderr(errors):
                code = status_main(["--root", str(ROOT), "--json-out", str(output)])
            self.assertEqual(code, 2)
            self.assertIn("replace failed", errors.getvalue())
            self.assertEqual(output.read_bytes(), b"previous")
            self.assertEqual(list(Path(d).glob("status.json.*.tmp")), [])

    def test_matrix_generation_and_check_are_reproducible_and_fail_closed(self):
        with tempfile.TemporaryDirectory() as d:
            output = Path(d) / "matrix.json"
            command = [sys.executable, str(ROOT / "tools/project_status.py"),
                       "--support-matrix-out", str(output)]
            generated = subprocess.run(command, capture_output=True, text=True, check=False)
            self.assertEqual(generated.returncode, 0, generated.stderr)
            checked = subprocess.run(command + ["--check-support-matrix"],
                                     capture_output=True, text=True, check=False)
            self.assertEqual(checked.returncode, 0, checked.stderr)
            output.write_text("{}\n", encoding="utf-8")
            stale = subprocess.run(command + ["--check-support-matrix"],
                                   capture_output=True, text=True, check=False)
            self.assertEqual(stale.returncode, 1)


if __name__ == "__main__":
    unittest.main()
