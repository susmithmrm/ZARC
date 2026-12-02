# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Regression tests for optimization-safe, repository-confined realization validation."""
import ast
import contextlib
import copy
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "docs"))
import verify_realization as realization


OPTIMIZED_MAIN = (
    "import sys; "
    "sys.path.insert(0, sys.argv[1]); "
    "import verify_realization as validator; "
    "raise SystemExit(validator.main(sys.argv[2]))"
)


class RealizationValidationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture_temp = tempfile.TemporaryDirectory()
        cls.fixture_root = Path(cls.fixture_temp.name) / "repository"
        cls.fixture_root.mkdir()
        catalog = realization.load_json(ROOT, "docs/realization/component-catalog.json")
        reference = realization.load_json(ROOT, "docs/realization/reference-design.json")
        companion = realization.load_json(ROOT, "docs/realization/companion-admission.json")
        paths = {
            ".gitattributes",
            "docs/architecture/BASELINE.json",
            "docs/architecture/12-Requirements-Verification.csv",
            "docs/architecture/realization/17-Development-Allocation.csv",
            "docs/architecture/09-Verification-Engineering.md",
            "docs/architecture/diagrams/D09.mmd",
            "docs/realization/component-catalog.json",
            "docs/realization/interface-catalog.json",
            "docs/realization/selection-model.json",
            "docs/realization/reference-design.json",
            "docs/realization/companion-admission.json",
            "tools/architecture_selection.py",
            "tools/evidence_io.py",
            "tools/timing_analysis.py",
        }
        paths.update(path.relative_to(ROOT).as_posix()
                     for path in (ROOT / "config/targets").glob("native-sim-*.json"))
        paths.update(path for component in catalog["components"]
                     for path in component["candidate_paths"])
        paths.update(path for finding in reference["retained_source_review"]
                     for path in finding["files"])
        paths.update(item["path"] for item in companion["evidence"])
        paths.update(item["manifest"] for item in reference["configuration_analysis"])
        paths.update(item["manifest"] for item in reference["profile_realization"])
        paths.add(reference["first_slice"]["source_manifest"])
        paths.add(companion["manifest"])
        for relative in sorted(paths):
            destination = cls.fixture_root / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / relative, destination)
        # Git applies .gitattributes only in a worktree; match the reviewed snapshot.
        subprocess.run(["git", "init", "-q"], cwd=cls.fixture_root, check=True)

    @classmethod
    def tearDownClass(cls):
        cls.fixture_temp.cleanup()

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "repository"
        shutil.copytree(self.fixture_root, self.root)
        self.outside = Path(self.temp.name) / "outside.json"
        self.outside.write_text('{"outside": true}\n', encoding="utf-8")
        self.catalog = realization.load_json(ROOT, "docs/realization/component-catalog.json")
        self.interfaces = realization.load_json(ROOT, "docs/realization/interface-catalog.json")
        self.selection = realization.load_json(ROOT, "docs/realization/selection-model.json")
        self.reference = realization.load_json(ROOT, "docs/realization/reference-design.json")
        self.companion = realization.load_json(ROOT, "docs/realization/companion-admission.json")
        self.canonical = realization.load_csv(
            ROOT, "docs/architecture/12-Requirements-Verification.csv", "ID")
        self.allocation = realization.load_csv(
            ROOT, "docs/architecture/realization/17-Development-Allocation.csv", "Requirement")

    @staticmethod
    def mutate_json(root, relative, mutation):
        path = root / relative
        data = json.loads(path.read_text(encoding="utf-8"))
        mutation(data)
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    def assert_invalid_json(self, relative, mutation, pattern=None):
        path = self.root / relative
        original = path.read_bytes()
        try:
            self.mutate_json(self.root, relative, mutation)
            if pattern is None:
                with self.assertRaises(realization.ValidationError):
                    realization.validate(self.root)
            else:
                with self.assertRaisesRegex(realization.ValidationError, pattern):
                    realization.validate(self.root)
        finally:
            path.write_bytes(original)

    def test_json_and_csv_inputs_are_strict(self):
        path = self.root / "docs/realization/selection-model.json"
        for text, message in (
            ('{"rules": [], "rules": []}', "duplicate JSON field"),
            ('{"value": NaN}', "nonfinite JSON number"),
            ('{"value": 1e9999}', "nonfinite JSON number"),
            ('[]', "must be an object"),
            ('{"rules":', "invalid JSON"),
        ):
            with self.subTest(text=text):
                path.write_text(text, encoding="utf-8")
                with self.assertRaisesRegex(realization.ValidationError, message):
                    realization.load_json(self.root, "docs/realization/selection-model.json")
        path = self.root / "docs/architecture/12-Requirements-Verification.csv"
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace('"Evidence"', '"Unknown"', 1), encoding="utf-8")
        with self.assertRaisesRegex(realization.ValidationError, "CSV schema mismatch"):
            realization.validate(self.root)

    def test_import_is_safe_and_valid_result_is_structured(self):
        imported = subprocess.run(
            [sys.executable, "-B", "-c",
             "import sys; sys.path.insert(0, sys.argv[1]); import verify_realization",
             str(ROOT / "docs")],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(imported.returncode, 0, imported.stderr)
        self.assertEqual(imported.stdout, "")
        self.assertEqual(imported.stderr, "")
        result = realization.validate(ROOT)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["counts"]["primary_allocations"], 267)
        self.assertEqual(result["counts"]["responsibility_areas"], 28)
        self.assertEqual(result["counts"]["interface_families"], 18)
        self.assertEqual(result["negative_checks"], 7)
        self.assertIs(result["semantic_approval"], False)
        self.assertEqual(result["product_admission"], "NOT_ASSERTED")
        self.assertEqual(realization.validate(self.root)["counts"], result["counts"])

    def test_tool_helpers_are_loaded_from_validated_root(self):
        for root in (ROOT, self.root):
            with self.subTest(root=root):
                module = realization._load_tool(root, "architecture_selection")
                self.assertEqual(Path(module.load_json.__globals__["__file__"]).resolve().parent,
                                 (root / "tools").resolve())

    def test_validator_has_no_assert_statements(self):
        tree = ast.parse(Path(realization.__file__).read_text(encoding="utf-8"))
        self.assertEqual([node.lineno for node in ast.walk(tree) if isinstance(node, ast.Assert)], [])

    def test_catalog_mutations_are_rejected(self):
        mutations = (
            ("missing", lambda data: data["components"][0]["requirements"].pop()),
            ("duplicate", lambda data: data["components"][1]["requirements"].append(
                data["components"][0]["requirements"][0])),
            ("interface", lambda data: data["components"][0]["interfaces"].append(
                "UNKNOWN_INTERFACE")),
            ("missing_review", lambda data: data["components"][0]["design_review"].pop()),
            ("unknown_requirement", lambda data: data["components"][0]["requirements"].append(
                "UNKNOWN_REQUIREMENT")),
            ("promoted_component", lambda data: data["components"][0].update(status="APPROVED")),
            ("promoted_verification", lambda data: data["components"][0]["design_review"][0][
                "verification_reference"].update(status="PASS")),
        )
        for label, mutation in mutations:
            with self.subTest(mutation=label):
                invalid = copy.deepcopy(self.catalog)
                mutation(invalid)
                with self.assertRaises(realization.ValidationError):
                    realization.check(invalid, self.interfaces, self.canonical,
                                      self.allocation, ROOT)

    def test_graph_mutations_are_rejected(self):
        graph = self.reference["first_slice"]["graph"]
        component_ids = {component["id"] for component in self.catalog["components"]}
        mutations = (
            ("cycle", lambda data: data["startup_edges"].append(["execution", "native"])),
            ("duplicate_resource", lambda data: data["resources"].append(data["resources"][0])),
            ("missing_unit_member", lambda data: data["deployment_units"][0]["members"].pop()),
            ("unknown_node", lambda data: data["startup_edges"].append(
                ["UNKNOWN_NODE", "native"])),
            ("promoted_graph", lambda data: data.update(status="RESOLVED_BUILD")),
        )
        for label, mutation in mutations:
            with self.subTest(mutation=label):
                invalid = copy.deepcopy(graph)
                mutation(invalid)
                pattern = "cycle" if label == "cycle" else None
                with self.assertRaisesRegex(realization.ValidationError, pattern or "."):
                    realization.check_graph(invalid, component_ids)

    def test_selection_and_service_cycles_and_unknown_ids_are_rejected(self):
        cyclic_rules = {
            "a": {"prerequisites": ["b"], "conditional_dependencies": []},
            "b": {"prerequisites": ["a"], "conditional_dependencies": []},
        }
        with self.assertRaisesRegex(realization.ValidationError, "cycle"):
            realization.check_selection_cycles(cyclic_rules)
        unknown_rule = {
            "a": {"prerequisites": ["UNKNOWN_RULE"], "conditional_dependencies": []},
        }
        with self.assertRaisesRegex(realization.ValidationError, "unknown ID"):
            realization.check_selection_cycles(unknown_rule)
        invalid = copy.deepcopy(self.companion["proposed"])
        invalid["service_dependencies"][0]["requires"].append("local_authority")
        with self.assertRaisesRegex(realization.ValidationError, "cycle"):
            realization.check_service_dependencies(invalid)
        invalid = copy.deepcopy(self.companion["proposed"])
        invalid["service_dependencies"][0]["requires"].append("UNKNOWN_SERVICE")
        with self.assertRaisesRegex(realization.ValidationError, "unknown ID"):
            realization.check_service_dependencies(invalid)

    def test_repository_path_resolver_rejects_unsafe_forms(self):
        valid = realization.resolve_repo_path(
            self.root, "docs/architecture/BASELINE.json")
        self.assertEqual(valid, (self.root / "docs/architecture/BASELINE.json").resolve())
        invalid_paths = (
            str(self.outside),
            "C:/Windows/win.ini",
            "C:relative.json",
            "docs\\architecture\\BASELINE.json",
            "../outside.json",
            "docs/architecture/../../outside.json",
            "docs//architecture/BASELINE.json",
            "docs/./architecture/BASELINE.json",
            "./docs/architecture/BASELINE.json",
            "docs/architecture/BASELINE.json/",
            "docs/architecture/MISSING.json",
            "docs/architecture",
        )
        for value in invalid_paths:
            with self.subTest(path=value), self.assertRaises(realization.ValidationError):
                realization.resolve_repo_path(self.root, value)

    def test_symlink_escape_is_rejected_before_reading(self):
        link = self.root / "escape-dir"
        try:
            link.symlink_to(self.outside.parent, target_is_directory=True)
        except OSError:
            if os.name != "nt":
                self.skipTest("directory symlinks unavailable")
            linked = subprocess.run(
                ["cmd.exe", "/c", "mklink", "/J", str(link), str(self.outside.parent)],
                capture_output=True, text=True, check=False,
            )
            if linked.returncode != 0:
                self.skipTest(f"directory links unavailable: {linked.stderr.strip()}")
        with self.assertRaisesRegex(realization.ValidationError, "escapes root"):
            realization.resolve_repo_path(self.root, "escape-dir/outside.json")
        self.assert_invalid_json(
            "docs/realization/reference-design.json",
            lambda data: data["first_slice"].update(
                source_manifest="escape-dir/outside.json"),
            "escapes root")

    def test_json_path_fields_use_the_confined_resolver(self):
        cases = (
            ("candidate", "docs/realization/component-catalog.json",
             lambda data: data["components"][0]["candidate_paths"].__setitem__(0, "../outside.json")),
            ("slice_source", "docs/realization/reference-design.json",
             lambda data: data["first_slice"].update(source_manifest="../outside.json")),
            ("profile", "docs/realization/reference-design.json",
             lambda data: data["profile_realization"][0].update(manifest="../outside.json")),
            ("retained_review", "docs/realization/reference-design.json",
             lambda data: data["retained_source_review"][0]["files"].__setitem__(
                 0, "../outside.json")),
            ("companion_manifest", "docs/realization/companion-admission.json",
             lambda data: data.update(manifest="../outside.json")),
            ("evidence", "docs/realization/companion-admission.json",
             lambda data: data["evidence"][0].update(path=str(self.outside))),
        )
        for label, relative, mutation in cases:
            with self.subTest(path_field=label):
                self.assert_invalid_json(relative, mutation, "path|relative|traversal|escapes")

    def test_invalid_state_promotion_is_rejected(self):
        cases = (
            ("catalog", "docs/realization/component-catalog.json",
             lambda data: data.update(status="APPROVED"), "state"),
            ("selection", "docs/realization/selection-model.json",
             lambda data: data.update(status="ADMITTED"), "state"),
            ("reference", "docs/realization/reference-design.json",
             lambda data: data.update(status="ADMITTED"), "state"),
            ("companion", "docs/realization/companion-admission.json",
             lambda data: data.update(status="ADMITTED"), "state"),
            ("gate", "docs/realization/companion-admission.json",
             lambda data: data["gates"][0].update(status="PASS"), "gate state"),
        )
        for label, relative, mutation, pattern in cases:
            with self.subTest(model=label):
                self.assert_invalid_json(relative, mutation, pattern)

    def test_unknown_ids_are_rejected(self):
        cases = (
            ("selection_rule", "docs/realization/selection-model.json",
             lambda data: data["rules"][0]["prerequisites"].append("UNKNOWN_RULE"),
             "prerequisite"),
            ("graph_node", "docs/realization/reference-design.json",
             lambda data: data["first_slice"]["graph"]["startup_edges"].append(
                 ["UNKNOWN_NODE", "native"]), "unknown node"),
            ("selection_fact", "docs/realization/companion-admission.json",
             lambda data: data["selection"]["facts"].append(
                 {"key": "unknown.fact", "value": True, "evidence": ["E01"]}),
             "unknown input"),
            ("evidence", "docs/realization/companion-admission.json",
             lambda data: data["evidence"][0].update(id="UNKNOWN_EVIDENCE"), "evidence"),
        )
        for label, relative, mutation, pattern in cases:
            with self.subTest(id_type=label):
                self.assert_invalid_json(relative, mutation, pattern)

    def test_timing_lifecycle_and_evidence_semantics_are_preserved(self):
        cases = (
            ("timing", "docs/realization/reference-design.json",
             lambda data: data["configuration_analysis"][0]["conditional_results"][0].update(
                 conditional_response_us=0), "response mismatch"),
            ("lifecycle", "docs/realization/reference-design.json",
             lambda data: data["lifecycle_model"]["transitions"][0].update(to="UNKNOWN"),
             "lifecycle/diagram"),
            ("evidence_anchor", "docs/realization/companion-admission.json",
             lambda data: data["evidence"][0].update(anchor="missing reviewed anchor"),
             "anchor missing"),
            ("evidence_digest", "docs/realization/companion-admission.json",
             lambda data: data["evidence"][0].update(git_blob_sha="0" * 40),
             "reviewed source changed"),
        )
        for label, relative, mutation, pattern in cases:
            with self.subTest(check=label):
                self.assert_invalid_json(relative, mutation, pattern)

    def test_maintained_source_identity_is_exact_and_keeps_anchor_checks(self):
        item = next(item for item in self.companion["evidence"]
                    if item["path"] == "tools/target_manifest.py")
        path = self.root / item["path"]
        original = path.read_bytes()
        self.assertIn(item["anchor"].encode("utf-8"), original)
        try:
            path.write_bytes(original + b"\n# unreviewed maintained-source change\n")
            with self.assertRaisesRegex(realization.ValidationError, "reviewed source changed"):
                realization.validate(self.root)
            path.write_bytes(original.replace(item["anchor"].encode("utf-8"), b"missing anchor"))
            digest = subprocess.check_output(
                ["git", "hash-object", "--path=" + item["path"], str(path)],
                cwd=self.root, text=True,
            ).strip()
            with mock.patch.dict(realization.MAINTAINED_SOURCE_BLOBS, {item["path"]: digest}), \
                    self.assertRaisesRegex(realization.ValidationError, "anchor missing"):
                realization.validate(self.root)
        finally:
            path.write_bytes(original)

    def test_rf06_runtime_successor_retains_exact_e17_anchor_and_identity(self):
        item = next(item for item in self.companion["evidence"]
                    if item["path"] == "src/runtime.c")
        self.assertEqual(item["source_review_git_blob_sha"], "a305138e05e2ffffbca7fcc6f2d08edbd77827de")
        self.assertEqual(item["git_blob_sha"], "62f9f19576c94780d6fde0ce1277e72c5b77c084")
        path = self.root / item["path"]
        original = path.read_bytes()
        anchor = item["anchor"].encode("utf-8")
        self.assertIn(anchor, original)
        try:
            path.write_bytes(original + b"\n/* unreviewed runtime edit */\n")
            with self.assertRaisesRegex(realization.ValidationError, "reviewed source changed"):
                realization.validate(self.root)
            path.write_bytes(original.replace(anchor, b"missing anchor"))
            digest = subprocess.check_output(
                ["git", "hash-object", "--path=" + item["path"], str(path)],
                cwd=self.root, text=True,
            ).strip()
            with mock.patch.dict(realization.MAINTAINED_SOURCE_BLOBS, {item["path"]: digest}), \
                    self.assertRaisesRegex(realization.ValidationError, "anchor missing"):
                realization.validate(self.root)
        finally:
            path.write_bytes(original)

    def test_main_prints_pass_only_after_validation(self):
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            result = realization.main(self.root)
        self.assertEqual(result, 0)
        self.assertTrue(stdout.getvalue().startswith("PASS:"))
        self.assertEqual(stderr.getvalue(), "")
        self.mutate_json(
            self.root, "docs/realization/component-catalog.json",
            lambda data: data.update(status="APPROVED"))
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            result = realization.main(self.root)
        self.assertEqual(result, 1)
        self.assertEqual(stdout.getvalue(), "")
        self.assertIn("FAIL:", stderr.getvalue())
        self.assertNotIn("PASS", stderr.getvalue())

    def test_optimized_cli_rejects_cycle_without_printing_pass(self):
        self.mutate_json(
            self.root, "docs/realization/reference-design.json",
            lambda data: data["first_slice"]["graph"]["startup_edges"].append(
                ["execution", "native"]))
        result = subprocess.run(
            [sys.executable, "-O", "-B", "-c", OPTIMIZED_MAIN,
             str(ROOT / "docs"), str(self.root)],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("cycle", result.stderr)
        self.assertNotIn("RecursionError", result.stderr)
        self.assertNotIn("PASS", result.stdout + result.stderr)

    def test_optimized_cli_rejects_invalid_state_promotion(self):
        self.mutate_json(
            self.root, "docs/realization/selection-model.json",
            lambda data: data.update(status="ADMITTED"))
        result = subprocess.run(
            [sys.executable, "-O", "-B", "-c", OPTIMIZED_MAIN,
             str(ROOT / "docs"), str(self.root)],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("state", result.stderr)
        self.assertNotIn("PASS", result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
