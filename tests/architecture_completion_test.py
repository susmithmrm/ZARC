# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs"))
import verify_architecture_completion as gate


class ArchitectureCompletionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = gate.load_json(ROOT / "docs/detailed-design/architecture-completion.json")

    def test_complete_review_record(self):
        result = gate.validate(self.model)
        self.assertEqual(result["packages"], 6)
        self.assertEqual(result["components"], 28)
        self.assertEqual(result["interfaces"], 18)
        self.assertEqual(result["requirements"], 267)
        self.assertEqual(result["documented_requirements"], 267)
        self.assertEqual(result["documented_primary_interfaces"], 18)
        self.assertEqual(result["documented_reference_patterns"], 18)
        self.assertGreaterEqual(result["public_headers"], 19)
        self.assertGreater(result["public_symbols"], 90)
        self.assertEqual(result["admission"], "NOT_ADMITTED")
        self.assertEqual(result["acceptance"], "NOT_RUN")

    def test_package_document_requires_exact_requirement_and_interface_coverage(self):
        text = " ".join(gate.EVIDENCE_CLASSES) + " ZARC-SYS-010 I04"
        with self.assertRaisesRegex(ValueError, "requirement coverage"):
            gate.validate_package_document(text, {"ZARC-SYS-010", "ZARC-SYS-011"}, {"I04"})
        with self.assertRaisesRegex(ValueError, "primary interface coverage"):
            gate.validate_package_document(text, {"ZARC-SYS-010"}, {"I04", "I11"})

    def test_package_document_requires_supporting_interface_coverage(self):
        text = " ".join(gate.EVIDENCE_CLASSES) + " ZARC-SYS-010 I04"
        with self.assertRaisesRegex(ValueError, "supporting interface coverage"):
            gate.validate_package_document(text, {"ZARC-SYS-010"}, {"I04"}, {"I11"})

    def test_package_document_requires_evidence_classes(self):
        text = "ZARC-SYS-010 I04 " + " ".join(gate.EVIDENCE_CLASSES[:-1])
        with self.assertRaisesRegex(ValueError, "evidence class: OPEN_EXTERNAL"):
            gate.validate_package_document(text, {"ZARC-SYS-010"}, {"I04"})

    def test_reference_pattern_coverage_is_required(self):
        text = " ".join(gate.REFERENCE_PATTERNS[:-1])
        with self.assertRaisesRegex(ValueError, "reference pattern coverage: R09"):
            gate.validate_reference_patterns(text)

    def test_missing_component_is_rejected(self):
        model = copy.deepcopy(self.model)
        model["packages"][0]["components"] = []
        model["packages"][0]["requirement_count"] = 0
        with self.assertRaisesRegex(ValueError, "package components"):
            gate.validate(model)

    def test_duplicate_component_assignment_is_rejected(self):
        model = copy.deepcopy(self.model)
        model["packages"][1]["components"].append("C01")
        model["packages"][1]["requirement_count"] += 14
        with self.assertRaisesRegex(ValueError, "component package coverage"):
            gate.validate(model)

    def test_wrong_requirement_count_is_rejected(self):
        model = copy.deepcopy(self.model)
        model["packages"][0]["requirement_count"] = 13
        with self.assertRaisesRegex(ValueError, "package requirement count"):
            gate.validate(model)

    def test_missing_interface_is_rejected(self):
        model = copy.deepcopy(self.model)
        model["interfaces"].pop()
        with self.assertRaisesRegex(ValueError, "interface package coverage"):
            gate.validate(model)

    def test_duplicate_interface_coverage_is_rejected(self):
        model = copy.deepcopy(self.model)
        model["interfaces"].append(copy.deepcopy(model["interfaces"][0]))
        with self.assertRaisesRegex(ValueError, "interface package coverage"):
            gate.validate(model)

    def test_duplicate_interface_package_reference_is_rejected(self):
        model = copy.deepcopy(self.model)
        model["interfaces"][0]["supporting_packages"].append(model["interfaces"][0]["primary_package"])
        with self.assertRaisesRegex(ValueError, "duplicate interface package"):
            gate.validate(model)

    def test_interface_requires_a_participating_component(self):
        model = copy.deepcopy(self.model)
        model["interfaces"][0]["primary_package"] = "WP01"
        model["interfaces"][0]["supporting_packages"] = []
        with self.assertRaisesRegex(ValueError, "interface has no package participant"):
            gate.validate(model)

    def test_gate_promotion_is_rejected(self):
        model = copy.deepcopy(self.model)
        model["admission_gates"][0]["status"] = "PASS"
        with self.assertRaisesRegex(ValueError, "admission gate state"):
            gate.validate(model)

    def test_acceptance_promotion_is_rejected(self):
        model = copy.deepcopy(self.model)
        model["acceptance"]["trace_status"] = "PASS"
        with self.assertRaisesRegex(ValueError, "acceptance state"):
            gate.validate(model)

    def test_missing_document_is_rejected(self):
        model = copy.deepcopy(self.model)
        model["documents"][0]["path"] = "docs/detailed-design/not-present.md"
        with self.assertRaisesRegex(ValueError, "missing file"):
            gate.validate(model)

    def test_closed_delta_is_rejected(self):
        model = copy.deepcopy(self.model)
        model["open_deltas"][0]["status"] = "CLOSED"
        with self.assertRaisesRegex(ValueError, "open delta metadata"):
            gate.validate(model)

    def test_unknown_source_commit_is_rejected(self):
        model = copy.deepcopy(self.model)
        model["source_observation"]["commit"] = "0" * 40
        with self.assertRaises(ValueError):
            gate.validate(model)

    def test_changed_reviewed_blob_is_rejected(self):
        original = gate.blob
        def changed(root, path):
            return "0" * 40 if path == "src/domain.c" else original(root, path)
        with mock.patch.object(gate, "blob", side_effect=changed):
            with self.assertRaisesRegex(ValueError, "reviewed source changed"):
                gate.validate(self.model)

    def test_historical_text_line_endings_are_canonicalized(self):
        commit = self.model["source_observation"]["commit"]
        path = "apps/controller_pc.c"
        self.assertEqual(gate.historical_blob(ROOT, commit, path), gate.blob(ROOT, path))

    def test_api_missing_symbol_is_rejected(self):
        api = gate.load_json(ROOT / self.model["observed_api"]["json"])
        api["headers"][0]["symbols"].pop()
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "api.json"
            path.write_text(json.dumps(api), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "public symbol inventory differs"):
                gate.validate_api(ROOT, path, self.model["source_observation"]["commit"])

    def test_api_changed_declaration_is_rejected(self):
        api = gate.load_json(ROOT / self.model["observed_api"]["json"])
        api["headers"][0]["symbols"][0]["declaration"] = "int " + api["headers"][0]["symbols"][0]["declaration"]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "api.json"
            path.write_text(json.dumps(api), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "declaration differs"):
                gate.validate_api(ROOT, path, self.model["source_observation"]["commit"])

    def test_api_contract_field_is_required(self):
        api = gate.load_json(ROOT / self.model["observed_api"]["json"])
        del api["headers"][0]["symbols"][0]["ownership_lifetime"]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "api.json"
            path.write_text(json.dumps(api), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "missing API contract field"):
                gate.validate_api(ROOT, path, self.model["source_observation"]["commit"])

    def test_duplicate_json_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "duplicate.json"
            path.write_text('{"schema": 1, "schema": 1}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate JSON field"):
                gate.load_json(path)

    def test_all_public_headers_have_declarations(self):
        for path in sorted((ROOT / "include/zarc").glob("*.h")):
            with self.subTest(header=path.name):
                self.assertTrue(gate.public_declarations(path))


if __name__ == "__main__":
    unittest.main()
