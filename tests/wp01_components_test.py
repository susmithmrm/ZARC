# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import copy
from contextlib import redirect_stderr
import hashlib
import io
import json
import os
import shutil
import subprocess
import tempfile
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from wp01_components import compose, main as components_main
from wp01_graph import canonical, load_json

FIX = ROOT / "tests/fixtures/wp01"


class ComponentTests(unittest.TestCase):
    def setUp(self):
        self.source, self.view, self.replacement, self.allocation = [
            load_json(FIX / (name + ".json")) for name in ("source", "view", "replacement", "composition")]

    def test_standalone_and_composition(self):
        one = copy.deepcopy(self.allocation)
        one["bindings"] = []
        self.assertEqual(compose([self.source], one)["startup_order"], ["sample_source"])
        result = compose([self.source, self.view], self.allocation)
        self.assertEqual(result["startup_order"], ["sample_source", "sample_view"])
        self.assertEqual(canonical(result), canonical(compose([self.view, self.source], self.allocation)))
        self.assertEqual(result["status"], "METADATA_COMPATIBLE_CANDIDATE_NOT_ADMITTED")

    def test_metadata_replacement(self):
        first = compose([self.source, self.view], self.allocation)
        second = compose([self.replacement, self.view], self.allocation)
        self.assertNotEqual(first["component_fingerprints"]["sample_source"],
                            second["component_fingerprints"]["sample_source"])
        self.assertEqual(first["component_fingerprints"]["sample_view"],
                         second["component_fingerprints"]["sample_view"])
        self.assertEqual(first["bindings"], second["bindings"])

    def test_separate_object_build_and_replacement(self):
        # Both package variants and the consumer are same-author laboratory
        # fixtures. Independent supplier review and native placement stay open.
        compose([self.source, self.view], self.allocation)
        compose([self.replacement, self.view], self.allocation)
        compiler = shutil.which(os.environ.get("CC", "cc"))
        if compiler is None:
            self.skipTest("WP01 separate-object fixture requires a GCC-compatible C17 compiler")
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            def compile_object(path, output):
                subprocess.run([compiler, "-std=c17", "-Wall", "-Wextra", "-Werror",
                                "-pedantic", "-I", str(FIX), "-c", str(path),
                                "-o", str(output)], check=True)
            def build_run(name, inputs):
                exe = tmp / (name + (".exe" if sys.platform == "win32" else ""))
                subprocess.run([compiler, *map(str, inputs), "-o", str(exe)], check=True)
                subprocess.run([str(exe)], check=True)
            view, stand, combined = (tmp / (name + ".o") for name in
                                     ("view", "standalone", "combined"))
            compile_object(ROOT / self.view["build_ref"], view)
            compile_object(FIX / "standalone.c", stand)
            compile_object(FIX / "combined.c", combined)
            view_digest = hashlib.sha256(view.read_bytes()).hexdigest()
            for name, package in (("original", self.source), ("replacement", self.replacement)):
                obj = tmp / (name + ".o")
                compile_object(ROOT / package["build_ref"], obj)
                build_run(name + "-standalone", [stand, obj])
                build_run(name + "-combined", [combined, view, obj])
                self.assertEqual(hashlib.sha256(view.read_bytes()).hexdigest(), view_digest)

    def test_invalid_compositions(self):
        for label, mutate in (
            ("duplicate identity", lambda p,a: p.append(copy.deepcopy(p[0]))),
            ("missing dependency", lambda p,a: p.pop(0)),
            ("cycle", lambda p,a: p[0]["dependencies"].append(
                {"id": "sample_view", "interface_release": "1.0.0"})),
            ("version mismatch", lambda p,a: p[0]["ports"][0].update(version="2.0.0")),
            ("type mismatch", lambda p,a: p[0]["ports"][0].update(type="bool", unit="boolean")),
            ("bad unit", lambda p,a: p[0]["ports"][0].update(unit="seconds")),
            ("implicit compatibility", lambda p,a: p[0]["ports"][0].update(version_evolution="automatic")),
            ("wrong delivery", lambda p,a: p[0]["ports"][0].update(delivery="counted")),
            ("invalid trigger", lambda p,a: p[0]["runnables"][0].update(trigger="unknown")),
            ("missing allocation", lambda p,a: p[0]["runnables"][0].pop("stack_bytes")),
            ("allocation overflow", lambda p,a: a["budgets"].update(ram_bytes=1023)),
            ("unbound input", lambda p,a: a["bindings"].clear()),
            ("duplicate input", lambda p,a: a["bindings"].append(copy.deepcopy(a["bindings"][0]))),
            ("unresolved port", lambda p,a: a["bindings"][0].update(output="missing")),
            ("unsupported placement", lambda p,a: a.update(placement="physical")),
            ("bad lifecycle", lambda p,a: p[0]["lifecycle"].pop()),
            ("missing package evidence", lambda p,a: p[0].pop("conformance_ref")),
            ("boolean as budget", lambda p,a: p[0]["resources"].update(queue_slots=True)),
        ):
            with self.subTest(label=label):
                packages, allocation = copy.deepcopy([self.source, self.view]), copy.deepcopy(self.allocation)
                mutate(packages, allocation)
                with self.assertRaises(ValueError):
                    compose(packages, allocation)

    def test_cli_rejects_duplicate_and_nonfinite_json_without_replacing_output(self):
        valid = json.dumps(self.allocation)
        cases = (
            (valid.replace('"schema": 1', '"schema": 1, "schema": 1', 1),
             "duplicate JSON field"),
            (valid.replace('"ram_bytes": 1024', '"ram_bytes": NaN', 1),
             "nonfinite JSON number"),
        )
        with tempfile.TemporaryDirectory() as d:
            work = Path(d)
            allocation = work / "allocation.json"
            output = work / "composition.json"
            output.write_bytes(b"previous")
            for raw, message in cases:
                with self.subTest(message=message):
                    allocation.write_text(raw, encoding="utf-8")
                    result = subprocess.run(
                        [sys.executable, str(ROOT / "tools/wp01_components.py"),
                         str(allocation), str(FIX / "source.json"),
                         str(FIX / "view.json"), "--out", str(output)],
                        capture_output=True, text=True, check=False, timeout=30)
                    self.assertEqual(result.returncode, 1, result.stderr)
                    self.assertIn(message, result.stderr)
                    self.assertEqual(output.read_bytes(), b"previous")

    def test_atomic_output_failure_preserves_previous_composition(self):
        with tempfile.TemporaryDirectory() as d:
            output = Path(d) / "composition.json"
            output.write_bytes(b"previous")
            argv = ["wp01_components.py", str(FIX / "composition.json"),
                    str(FIX / "source.json"), str(FIX / "view.json"), "--out", str(output)]
            errors = io.StringIO()
            with mock.patch.object(sys, "argv", argv), \
                    mock.patch("evidence_io.os.replace", side_effect=OSError("replace failed")), \
                    redirect_stderr(errors), self.assertRaises(SystemExit) as failure:
                components_main()
            self.assertEqual(failure.exception.code, 1)
            self.assertIn("replace failed", errors.getvalue())
            self.assertEqual(output.read_bytes(), b"previous")
            self.assertEqual(list(Path(d).glob("composition.json.*.tmp")), [])


if __name__ == "__main__":
    unittest.main()
