# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import copy
from contextlib import redirect_stderr
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from swe2_feasibility import evaluate, main as feasibility_main
from swe2_native_evidence import git_environment
from wp01_graph import load_json


class FeasibilityTests(unittest.TestCase):
    def setUp(self):
        self.manifest = load_json(ROOT / "config/targets/native-sim-companion.json")
        self.evidence = {
            "status": "NATIVE_LINK_STORAGE_EVIDENCE_NOT_ADMITTED",
            "evidence_commit": "synthetic test evidence",
            "profiles": [{"profile": "companion", "queues": [
                {"queue": "test", "storage": {"source_declared_slots": 2, "storage_bytes": 112},
                 "objects": [{"bytes": 72}]}]}]}

    def test_conditional_only(self):
        original = copy.deepcopy(self.manifest)
        result = evaluate(self.manifest, self.evidence)
        self.assertEqual(self.manifest, original)
        self.assertEqual(result["status"], "CONDITIONAL_ALTERNATIVE_ANALYSIS_NOT_ADMITTED")
        self.assertEqual(result["retained_synchronous"]["remaining_nominal_deadline_after_timeout_allowance_us"], 0)
        self.assertFalse(result["retained_synchronous"]["supported_response_time_analysis"])
        self.assertEqual(result["timing_verdict"], "OPEN_NO_APPROVED_BOUNDS")
        rows = result["candidate_nonblocking"]["scenarios"]
        self.assertEqual(rows[0]["response_analysis"]["controller_owner"]["response_us"], 1100)
        self.assertEqual(rows[0]["response_analysis"]["virtual_device"]["response_us"], 1600)
        self.assertTrue(rows[0]["conditional_completion_before_next_nominal_release"])
        self.assertFalse(rows[-1]["conditional_individual_deadlines"])
        self.assertEqual(result["static_queue_backing_bytes"], 112)
        self.assertEqual(result["static_queue_object_bytes"], 72)

    def test_reject_unresolved_storage(self):
        self.evidence["profiles"][0]["queues"][0]["storage"] = None
        with self.assertRaises(ValueError):
            evaluate(self.manifest, self.evidence)

    def test_cli_rejects_duplicate_and_nonfinite_json_without_replacing_output(self):
        valid = json.dumps(self.evidence)
        cases = (
            (valid[:-1] + ',"status":"NATIVE_LINK_STORAGE_EVIDENCE_NOT_ADMITTED"}',
             "duplicate JSON field"),
            (valid.replace('"storage_bytes": 112', '"storage_bytes": Infinity', 1),
             "nonfinite JSON number"),
        )
        with tempfile.TemporaryDirectory() as d:
            work = Path(d)
            evidence = work / "link.json"
            output = work / "feasibility.json"
            output.write_bytes(b"previous")
            for raw, message in cases:
                with self.subTest(message=message):
                    evidence.write_text(raw, encoding="utf-8")
                    result = subprocess.run(
                        [sys.executable, str(ROOT / "tools/swe2_feasibility.py"),
                         "--link-report", str(evidence), "--out", str(output)],
                        capture_output=True, text=True, check=False, timeout=30)
                    self.assertEqual(result.returncode, 1, result.stderr)
                    self.assertIn(message, result.stderr)
                    self.assertEqual(output.read_bytes(), b"previous")

    def test_cli_rejects_wrong_source_revision_without_replacing_output(self):
        with tempfile.TemporaryDirectory() as d:
            work = Path(d)
            evidence = work / "link.json"
            self.evidence["evidence_commit"] = "0" * 40
            evidence.write_text(json.dumps(self.evidence), encoding="utf-8")
            output = work / "feasibility.json"
            output.write_bytes(b"previous")
            result = subprocess.run(
                [sys.executable, str(ROOT / "tools/swe2_feasibility.py"),
                 "--source-root", str(ROOT), "--link-report", str(evidence),
                 "--out", str(output)],
                capture_output=True, text=True, check=False, timeout=30)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn("source checkout commit differs", result.stderr)
            self.assertEqual(output.read_bytes(), b"previous")

    def test_cli_uses_committed_manifest_not_modified_worktree(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            env = git_environment()
            git = ["git", "-C", str(root)]
            subprocess.run(git + ["init", "--quiet"], env=env, check=True)
            subprocess.run(git + ["config", "user.name", "ZARC test"], env=env, check=True)
            subprocess.run(git + ["config", "user.email", "zarc-test@example.invalid"], env=env, check=True)
            subprocess.run(git + ["config", "commit.gpgsign", "false"], env=env, check=True)
            manifest = root / "config/targets/native-sim-companion.json"
            manifest.parent.mkdir(parents=True)
            manifest.write_text(json.dumps(self.manifest), encoding="utf-8")
            subprocess.run(git + ["add", "config"], env=env, check=True)
            subprocess.run(git + ["commit", "--quiet", "-m", "fixture"], env=env, check=True)
            self.evidence["evidence_commit"] = subprocess.check_output(
                git + ["rev-parse", "HEAD"], env=env, text=True).strip()
            changed = copy.deepcopy(self.manifest)
            next(t for t in changed["tasks"] if t["name"] == "controller_owner")["execution_us"] = 2000
            manifest.write_text(json.dumps(changed), encoding="utf-8")
            evidence = root / "link.json"
            evidence.write_text(json.dumps(self.evidence), encoding="utf-8")
            output = root / "feasibility.json"
            result = subprocess.run(
                [sys.executable, str(ROOT / "tools/swe2_feasibility.py"),
                 "--source-root", str(root), "--link-report", str(evidence), "--out", str(output)],
                capture_output=True, text=True, timeout=30, check=False, env=env)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(load_json(output), evaluate(self.manifest, self.evidence))
            self.assertNotEqual(load_json(output), evaluate(changed, self.evidence))

    def test_atomic_output_failure_preserves_previous_analysis(self):
        with tempfile.TemporaryDirectory() as d:
            work = Path(d)
            evidence = work / "link.json"
            self.evidence["evidence_commit"] = subprocess.check_output(
                ["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True,
                env=git_environment()).strip()
            evidence.write_text(json.dumps(self.evidence), encoding="utf-8")
            output = work / "feasibility.json"
            output.write_bytes(b"previous")
            argv = ["swe2_feasibility.py", "--link-report", str(evidence), "--out", str(output)]
            errors = io.StringIO()
            with mock.patch.object(sys, "argv", argv), \
                    mock.patch("evidence_io.os.replace", side_effect=OSError("replace failed")), \
                    redirect_stderr(errors), self.assertRaises(SystemExit) as failure:
                feasibility_main()
            self.assertEqual(failure.exception.code, 1)
            self.assertIn("replace failed", errors.getvalue())
            self.assertEqual(output.read_bytes(), b"previous")
            self.assertEqual(list(work.glob("feasibility.json.*.tmp")), [])


if __name__ == "__main__":
    unittest.main()
