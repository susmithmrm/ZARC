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
        cls.canonical = gate.validate_registers(ROOT)
        cls.components = gate.validate_catalog(
            ROOT, gate.load_json(ROOT / "docs/realization/component-catalog.json"), set(cls.canonical))
        cls.interfaces = gate.validate_interface_catalog(
            ROOT, gate.load_json(ROOT / "docs/realization/interface-catalog.json"), cls.components)

    def validate_model(self, model, interfaces=None):
        return gate.validate_completion_model(
            model, ROOT, self.components, self.interfaces if interfaces is None else interfaces, self.canonical)

    def validate_api_record(self, mutate=None, markdown_text=None):
        api = gate.load_json(ROOT / self.model["observed_api"]["json"])
        if mutate:
            mutate(api)
        if markdown_text is not None:
            headers = {header["path"]: header for header in api["headers"]}
            symbols = {symbol["name"]: symbol for header in api["headers"] for symbol in header["symbols"]}
            gate.validate_api_markdown(markdown_text, api, symbols, headers, api["units"])
            return len(headers), len(api["units"]), len(symbols)
        with tempfile.TemporaryDirectory() as temp:
            api_path = Path(temp) / "api.json"
            api_path.write_text(json.dumps(api), encoding="utf-8")
            return gate.validate_api(
                ROOT, api_path, self.model["source_observation"]["commit"], self.components,
                self.canonical, self.interfaces, self.model["observed_api"]["markdown"])

    def test_d02_quiesce_candidate_identity(self):
        for path, prior, successor in (
                (gate.D02_SOURCE_PATH, gate.D02_BASELINE_BLOB, gate.D02_CURRENT_BLOB),
                (gate.D02_TEST_PATH, gate.D02_TEST_BASELINE_BLOB, gate.D02_TEST_CURRENT_BLOB)):
            self.assertEqual(gate.historical_blob(ROOT, gate.SOURCE_COMMIT, path), prior)
            self.assertEqual(gate.historical_blob(ROOT, gate.TARGET_COMMIT, path), prior)
            self.assertEqual(gate.blob(ROOT, path), successor)
            original = gate.blob
            def changed(root, name):
                return "0" * 40 if name == path else original(root, name)
            with mock.patch.object(gate, "blob", side_effect=changed):
                with self.assertRaisesRegex(ValueError, "D02 candidate (source|test) identity changed|reviewed catalog candidate changed|reviewed API unit blob changed"):
                    gate.validate(self.model)

    def test_d11_simulated_interruption_test_identity(self):
        path = gate.D11_TEST_PATH
        self.assertEqual(gate.historical_blob(ROOT, gate.SOURCE_COMMIT, path), gate.D11_TEST_BASELINE_BLOB)
        self.assertEqual(gate.historical_blob(ROOT, gate.TARGET_COMMIT, path), gate.D11_TEST_BASELINE_BLOB)
        self.assertEqual(gate.blob(ROOT, path), gate.D11_TEST_CURRENT_BLOB)
        original = gate.blob
        def changed(root, name):
            return "0" * 40 if name == path else original(root, name)
        with mock.patch.object(gate, "blob", side_effect=changed):
            with self.assertRaisesRegex(ValueError, "D11 candidate test identity changed|reviewed catalog candidate changed"):
                gate.validate(self.model)

    def test_complete_review_record(self):
        result = gate.validate(self.model)
        self.assertEqual(result["packages"], 6)
        self.assertEqual(result["components"], 28)
        self.assertEqual(result["interfaces"], 18)
        self.assertEqual(result["requirements"], 267)
        self.assertEqual(result["documented_requirements"], 267)
        self.assertEqual(result["documented_primary_interfaces"], 18)
        self.assertEqual(result["documented_reference_patterns"], 18)
        self.assertEqual(result["public_headers"], 19)
        self.assertEqual(result["source_units"], 19)
        self.assertEqual(result["public_symbols"], 112)
        self.assertEqual(result["reviewed_source_files"], 112)
        self.assertEqual(result["reviewed_catalog_candidates"], 93)
        self.assertEqual(result["reviewed_candidate_c_tests"], 19)
        self.assertEqual(result["reachable_candidate_tests"], 19)
        self.assertEqual(result["api_verification_gaps"], ["zarc_cache_invalidate"])
        self.assertEqual(result["successor_cache_invalidation_test"], "tests/connect_tests.c")
        self.assertEqual(result["current_unmapped_api_test_references"], [])
        self.assertEqual(result["open_deltas"], 15)
        self.assertEqual(result["review_findings"], 14)
        self.assertEqual(result["admission"], "NOT_ADMITTED")
        self.assertEqual(result["acceptance"], "NOT_RUN")

    def test_package_document_requires_exact_requirement_and_interface_coverage(self):
        text = " ".join(gate.EVIDENCE_CLASSES) + " ZARC-SYS-010 I04"
        with self.assertRaisesRegex(ValueError, "requirement coverage"):
            gate.validate_package_document(text, {"ZARC-SYS-010", "ZARC-SYS-011"}, {"I04"})
        with self.assertRaisesRegex(ValueError, "package document interface set differs"):
            gate.validate_package_document(text, {"ZARC-SYS-010"}, {"I04", "I11"})

    def test_package_document_requires_exact_supporting_interface_coverage(self):
        text = " ".join(gate.EVIDENCE_CLASSES) + " ZARC-SYS-010 I04"
        with self.assertRaisesRegex(ValueError, "package document interface set differs: I11"):
            gate.validate_package_document(text, {"ZARC-SYS-010"}, {"I04"}, {"I11"})

    def test_package_document_requires_evidence_classes(self):
        text = "ZARC-SYS-010 I04 " + " ".join(gate.EVIDENCE_CLASSES[:-1])
        with self.assertRaisesRegex(ValueError, "evidence class: OPEN_EXTERNAL"):
            gate.validate_package_document(text, {"ZARC-SYS-010"}, {"I04"})

    def test_comments_and_fenced_code_cannot_satisfy_coverage(self):
        visible = gate.visible_markdown(
            "<!-- ZARC-SYS-010 I04 OPEN_EXTERNAL -->\n```text\nZARC-SYS-011 I11\n```\n")
        self.assertNotIn("ZARC-SYS-010", visible)
        self.assertNotIn("I04", visible)
        self.assertNotIn("OPEN_EXTERNAL", visible)

    def test_reference_pattern_coverage_is_required(self):
        text = " ".join(gate.REFERENCE_PATTERNS[:-1])
        with self.assertRaisesRegex(ValueError, "reference pattern coverage: R09"):
            gate.validate_reference_patterns(text)

    def test_missing_component_is_rejected(self):
        model = copy.deepcopy(self.model)
        model["packages"][0]["components"] = []
        model["packages"][0]["requirement_count"] = 0
        with self.assertRaisesRegex(ValueError, "WP01 components must not be empty"):
            self.validate_model(model)

    def test_duplicate_component_assignment_is_rejected(self):
        model = copy.deepcopy(self.model)
        model["packages"][1]["components"].append("C01")
        model["packages"][1]["requirement_count"] += 14
        with self.assertRaisesRegex(ValueError, "package component allocation: WP02"):
            self.validate_model(model)

    def test_wrong_requirement_count_is_rejected(self):
        model = copy.deepcopy(self.model)
        model["packages"][0]["requirement_count"] = 13
        with self.assertRaisesRegex(ValueError, "package requirement count"):
            self.validate_model(model)

    def test_missing_interface_is_rejected(self):
        model = copy.deepcopy(self.model)
        model["interfaces"].pop()
        with self.assertRaisesRegex(ValueError, "interface package coverage"):
            self.validate_model(model)

    def test_duplicate_interface_coverage_is_rejected(self):
        model = copy.deepcopy(self.model)
        model["interfaces"].append(copy.deepcopy(model["interfaces"][0]))
        with self.assertRaisesRegex(ValueError, "unknown or duplicate interface coverage: I01"):
            self.validate_model(model)

    def test_duplicate_interface_package_reference_is_rejected(self):
        model = copy.deepcopy(self.model)
        model["interfaces"][0]["supporting_packages"].append(model["interfaces"][0]["primary_package"])
        with self.assertRaisesRegex(ValueError, "interface package allocation: I01"):
            self.validate_model(model)

    def test_interface_requires_a_participating_component(self):
        interfaces = copy.deepcopy(self.interfaces)
        interfaces["I01"]["participants"] = ["C01"]
        with self.assertRaisesRegex(ValueError, "interface has no package participant: I01"):
            self.validate_model(self.model, interfaces)

    def test_gate_promotion_is_rejected(self):
        model = copy.deepcopy(self.model)
        model["admission_gates"][0]["status"] = "PASS"
        with self.assertRaisesRegex(ValueError, "admission gate state"):
            self.validate_model(model)

    def test_acceptance_promotion_is_rejected(self):
        model = copy.deepcopy(self.model)
        model["acceptance"]["trace_status"] = "PASS"
        with self.assertRaisesRegex(ValueError, "acceptance state"):
            self.validate_model(model)

    def test_missing_document_is_rejected(self):
        model = copy.deepcopy(self.model)
        model["documents"][0]["path"] = "docs/detailed-design/not-present.md"
        with self.assertRaisesRegex(ValueError, "document metadata: WP01"):
            self.validate_model(model)

    def test_closed_delta_is_rejected(self):
        model = copy.deepcopy(self.model)
        model["open_deltas"][0]["status"] = "CLOSED"
        with self.assertRaisesRegex(ValueError, "open delta status: D01"):
            self.validate_model(model)

    def test_unknown_source_commit_is_rejected(self):
        model = copy.deepcopy(self.model)
        model["source_observation"]["commit"] = "0" * 40
        with self.assertRaisesRegex(ValueError, "source observation identity"):
            gate.validate(model)

    def test_changed_reviewed_blob_is_rejected(self):
        original = gate.blob
        def changed(root, path):
            return "0" * 40 if path == "src/domain.c" else original(root, path)
        with mock.patch.object(gate, "blob", side_effect=changed):
            with self.assertRaisesRegex(ValueError, "reviewed source changed"):
                gate.validate(self.model)

    def test_target_maintainer_metadata_remains_exactly_pinned(self):
        for path, (baseline_blob, current_blob) in gate.TARGET_MAINTAINER_METADATA.items():
            with self.subTest(path=path):
                self.assertEqual(gate.historical_blob(ROOT, gate.SOURCE_COMMIT, path), baseline_blob)
                self.assertEqual(gate.historical_blob(ROOT, gate.TARGET_COMMIT, path), baseline_blob)
                self.assertEqual(gate.blob(ROOT, path), current_blob)
                original = gate.blob
                def changed(root, name):
                    return "0" * 40 if name == path else original(root, name)
                with mock.patch.object(gate, "blob", side_effect=changed):
                    with self.assertRaisesRegex(ValueError, "target maintainer metadata content changed"):
                        gate.validate(self.model)

    def test_d05_exact_source_correction_is_pinned(self):
        path = gate.D05_SOURCE_PATH
        historical = gate.git_bytes(ROOT, "cat-file", "blob", gate.SOURCE_COMMIT + ":" + path)
        current = (ROOT / path).read_bytes().replace(b"\r\n", b"\n")
        old = b"zarc_runtime_open(r,r->controller.link.session+1u,p->principal,1,0,now)"
        new = b"zarc_runtime_open(r,r->controller.link.session+1u,p->principal,ZARC_CONNECT_MAJOR,ZARC_CONNECT_MINOR,now)"
        self.assertEqual(historical.count(old), 1)
        intermediate = historical.replace(old, new)
        import hashlib
        self.assertEqual(hashlib.sha1(b"blob " + str(len(intermediate)).encode("ascii") + b"\0" + intermediate).hexdigest(),
                         gate.D05_INTERMEDIATE_BLOB)
        rf02_old = "   uint64_t id=get(q->payload,8);status=ZARC_CONN_UNKNOWN_OUTCOME;\n   for(size_t i=0;i<r->controller.link.count;++i){\n    const zarc_request_entry *e=&r->controller.link.entries[i];\n    if(e->intent.session==q->session&&e->intent.operation==ZARC_OP_DOMAIN&&e->intent.request_id==id){\n     status=allowed(p,ZARC_OP_REQUEST_STATUS,e->intent.domain)?\n      zarc_link_result(&r->controller.link,q->session,ZARC_OP_DOMAIN,id,now):ZARC_CONN_DENIED;break;\n    }\n   }".encode("utf-8")
        rf02_new = "   uint64_t id=get(q->payload,8);size_t i=0;\n   for(;id&&i<r->controller.link.count;++i){\n    const zarc_request_entry *e=&r->controller.link.entries[i];\n    if(e->intent.session==q->session&&e->intent.operation==ZARC_OP_DOMAIN&&e->intent.request_id==id){\n     status=allowed(p,ZARC_OP_REQUEST_STATUS,e->intent.domain)?\n      zarc_link_result(&r->controller.link,q->session,ZARC_OP_DOMAIN,id,now):ZARC_CONN_DENIED;break;\n    }\n   }\n   if(id&&i==r->controller.link.count)\n    status=allowed(p,ZARC_OP_REQUEST_STATUS,0)?ZARC_CONN_UNKNOWN_OUTCOME:ZARC_CONN_DENIED;".encode("utf-8")
        self.assertEqual(intermediate.count(rf02_old), 1)
        self.assertIn(new, current)
        self.assertIn(rf02_new, current)
        self.assertEqual(gate.historical_blob(ROOT, gate.SOURCE_COMMIT, path), gate.D05_BASELINE_BLOB)
        self.assertEqual(gate.blob(ROOT, path), gate.D05_CURRENT_BLOB)
        original = gate.blob
        def changed(root, name):
            return "0" * 40 if name == path else original(root, name)
        with mock.patch.object(gate, "blob", side_effect=changed):
            with self.assertRaisesRegex(ValueError, "D05 candidate source identity changed"):
                gate.validate(self.model)

    def test_rf02_exact_successor_test_pin(self):
        path = gate.RF02_TEST_PATH
        self.assertEqual(gate.historical_blob(ROOT, gate.SOURCE_COMMIT, path), gate.RF02_TEST_BASELINE_BLOB)
        self.assertEqual(gate.blob(ROOT, path), gate.RF02_TEST_CURRENT_BLOB)
        original = gate.blob
        def changed(root, name):
            return "0" * 40 if name == path else original(root, name)
        with mock.patch.object(gate, "blob", side_effect=changed):
            with self.assertRaisesRegex(ValueError, "RF02 candidate test identity changed|reviewed catalog candidate changed"):
                gate.validate(self.model)

    def test_successor_cache_invalidation_test_pin(self):
        path = gate.CACHE_INVALIDATION_TEST_PATH
        historical = gate.git_bytes(ROOT, "cat-file", "blob", gate.SOURCE_COMMIT + ":" + path)
        current = (ROOT / path).read_bytes().replace(b"\r\n", b"\n")
        marker = b" zarc_link stress;uint64_t tick=0,prior=0;"
        self.assertEqual(historical.count(marker), 1)
        prefix, suffix = historical.split(marker)
        self.assertTrue(current.startswith(prefix))
        self.assertTrue(current.endswith(marker + suffix))
        inserted = current[len(prefix):-(len(marker) + len(suffix))]
        self.assertIn(b"zarc_cache_invalidate(&cache);", inserted)
        self.assertIn(b"zarc_cache_invalidate(NULL);", inserted)
        self.assertEqual(gate.historical_blob(ROOT, gate.SOURCE_COMMIT, path), gate.CACHE_INVALIDATION_BASELINE_BLOB)
        self.assertEqual(gate.blob(ROOT, path), gate.CACHE_INVALIDATION_CURRENT_BLOB)
        original = gate.blob
        def changed(root, name):
            return "0" * 40 if name == path else original(root, name)
        with mock.patch.object(gate, "blob", side_effect=changed):
            with self.assertRaisesRegex(ValueError, "cache invalidation candidate test identity changed|reviewed catalog candidate changed"):
                gate.validate(self.model)

    def test_rf08_exact_source_correction_is_pinned(self):
        path = gate.RF08_SOURCE_PATH
        historical = gate.git_bytes(ROOT, "cat-file", "blob", gate.SOURCE_COMMIT + ":" + path)
        current = (ROOT / path).read_bytes().replace(b"\r\n", b"\n")
        old = b"if(c->valid&&c->boot==boot&&c->session==session&&(generation<c->generation||sequence<c->sequence))return false;"
        new = b"if(c->boot==boot&&c->session==session&&(generation<c->generation||sequence<c->sequence||(generation==c->generation&&value!=c->value)))return false;"
        self.assertEqual(historical.count(old), 1)
        self.assertIn(new, current)
        self.assertEqual(gate.historical_blob(ROOT, gate.SOURCE_COMMIT, path), gate.RF08_BASELINE_BLOB)
        self.assertEqual(gate.blob(ROOT, path), gate.RF08_CURRENT_BLOB)
        original = gate.blob
        def changed(root, name):
            return "0" * 40 if name == path else original(root, name)
        with mock.patch.object(gate, "blob", side_effect=changed):
            with self.assertRaisesRegex(ValueError, "RF08 candidate source identity changed"):
                gate.validate(self.model)

    def test_rf06_exact_source_and_test_pins(self):
        path = gate.RF06_SOURCE_PATH
        historical = gate.git_bytes(ROOT, "cat-file", "blob", gate.SOURCE_COMMIT + ":" + path)
        current = (ROOT / path).read_bytes().replace(b"\r\n", b"\n")
        old = " (void)zarc_composition_start(&r->composition);\n if(!zarc_composition_admits(&r->composition,1)||!zarc_composition_admits(&r->composition,2))return false;".encode("utf-8")
        new = " zarc_composition_status status=zarc_composition_start(&r->composition);\n if(status!=ZARC_COMPOSITION_OK&&status!=ZARC_COMPOSITION_DEGRADED){(void)zarc_composition_quiesce(&r->composition,now,now+cfg->deadline);(void)zarc_composition_stop(&r->composition);return false;}".encode("utf-8")
        self.assertEqual(historical.count(old), 1)
        self.assertIn(new, current)
        self.assertEqual(gate.historical_blob(ROOT, gate.SOURCE_COMMIT, path), gate.RF06_BASELINE_BLOB)
        self.assertEqual(gate.blob(ROOT, path), gate.RF06_CURRENT_BLOB)
        self.assertEqual(gate.historical_blob(ROOT, gate.SOURCE_COMMIT, gate.RF06_TEST_PATH),
                         gate.RF06_TEST_BASELINE_BLOB)
        self.assertEqual(gate.blob(ROOT, gate.RF06_TEST_PATH), gate.RF06_TEST_CURRENT_BLOB)
        original = gate.blob
        for changed_path, message in ((path, "RF06 candidate source identity changed"),
                                      (gate.RF06_TEST_PATH, "RF06 candidate test identity changed|reviewed catalog candidate changed")):
            def changed(root, name):
                return "0" * 40 if name == changed_path else original(root, name)
            with mock.patch.object(gate, "blob", side_effect=changed):
                with self.assertRaisesRegex(ValueError, message):
                    gate.validate(self.model)

    def test_rf09_exact_successor_test_pin(self):
        path = gate.RF09_TEST_PATH
        self.assertEqual(gate.historical_blob(ROOT, gate.SOURCE_COMMIT, path), gate.RF09_TEST_BASELINE_BLOB)
        self.assertEqual(gate.blob(ROOT, path), gate.RF09_TEST_CURRENT_BLOB)
        original = gate.blob
        def changed(root, name):
            return "0" * 40 if name == path else original(root, name)
        with mock.patch.object(gate, "blob", side_effect=changed):
            with self.assertRaisesRegex(ValueError, "RF09 candidate test identity changed|reviewed catalog candidate changed"):
                gate.validate(self.model)

    def test_rf13_exact_successor_pins(self):
        for path, historical, current in (
                (gate.RF13_SOURCE_PATH, gate.RF13_BASELINE_BLOB, gate.RF13_CURRENT_BLOB),
                (gate.RF13_TEST_PATH, gate.RF13_TEST_BASELINE_BLOB, gate.RF13_TEST_CURRENT_BLOB)):
            self.assertEqual(gate.historical_blob(ROOT, gate.SOURCE_COMMIT, path), historical)
            self.assertEqual(gate.blob(ROOT, path), current)
            original = gate.blob
            def changed(root, name):
                return "0" * 40 if name == path else original(root, name)
            with mock.patch.object(gate, "blob", side_effect=changed):
                with self.assertRaisesRegex(ValueError, "RF13 candidate (source|test) identity changed|reviewed catalog candidate changed"):
                    gate.validate(self.model)

    def test_canonical_project_name_governance_successor_is_exact(self):
        path = "AGENTS.md"
        prior = "820c90c569817187224f26038ebf64f5e4f44a4f"
        historical = gate.git_bytes(ROOT, "cat-file", "blob", prior + ":" + path)
        current = (ROOT / path).read_bytes().replace(b"\r\n", b"\n")
        marker = b"## 1. Authority and non-negotiable mission\n\n"
        paragraph = (b"The canonical project name is **Zephyr Automotive Real-Time Control (ZARC)**. "
                     b"Use the exact full name in public-facing project identity, page titles, metadata "
                     b"and first mentions where appropriate; use ZARC for subsequent references and "
                     b"preserve stable technical identifiers, upstream names, legal notices and "
                     b"immutable historical baselines. Do not invent alternate expansions of ZARC.\n\n")
        self.assertEqual(historical.count(marker), 1)
        self.assertIn(marker + paragraph, current)
        self.assertEqual(gate.historical_blob(ROOT, prior, path),
                         "bb359154eff25850470a0fed762a84ca24bf0a14")
        self.assertEqual(gate.blob(ROOT, path), "f000f6af51677c8230d73cb100f2e9ff0bbbee98")
        original = gate.blob
        def changed(root, name):
            return "0" * 40 if name == path else original(root, name)
        with mock.patch.object(gate, "blob", side_effect=changed):
            with self.assertRaisesRegex(ValueError, "reviewed catalog candidate changed: AGENTS.md"):
                gate.validate(self.model)

    def test_candidate_experiment_overlay_is_pinned_and_nonproduct(self):
        result = gate.validate(self.model)
        self.assertEqual(result["reviewed_source_files"], 112)
        overlay = self.model["source_observation"]["candidate_experiment_overlays"]
        self.assertEqual(len(overlay), 1 + len(gate.SOURCE_SUCCESSOR_BLOBS))
        self.assertEqual({row["path"] for row in overlay},
                         {gate.PROBE_OVERLAY_PATH} | set(gate.SOURCE_SUCCESSOR_BLOBS))
        self.assertNotIn(gate.PROBE_OVERLAY_PATH,
                         {path for component in self.components.values() for path in component["candidate_paths"]})

    def test_candidate_experiment_overlay_rejects_path_hash_and_purpose_drift(self):
        mutations = (
            (lambda model: model["source_observation"]["candidate_experiment_overlays"][0].update(
                path="src/unlisted.c"), "candidate experiment overlay path"),
            (lambda model: model["source_observation"]["candidate_experiment_overlays"][0].update(
                current_blob="0" * 40), "candidate experiment overlay content changed"),
            (lambda model: model["source_observation"]["candidate_experiment_overlays"][0].update(
                purpose="product runtime"), "candidate experiment overlay purpose"),
        )
        for mutate, message in mutations:
            with self.subTest(message=message):
                model = copy.deepcopy(self.model)
                mutate(model)
                with self.assertRaisesRegex(ValueError, message):
                    gate.validate(model)

    def test_sdk_experiment_additions_are_pinned_and_nonhistorical(self):
        result = gate.validate(self.model)
        self.assertEqual(result["reviewed_source_files"], 112)
        items = self.model["source_observation"]["candidate_experiment_additions"]
        self.assertEqual({row["path"] for row in items}, gate.SDK_ADDITION_PATHS)
        self.assertTrue(all(gate.blob(ROOT, row["path"]) == row["current_blob"] for row in items))

    def test_sdk_experiment_additions_reject_drift(self):
        for mutate, message in (
            (lambda items: items.pop(), "candidate experiment addition set"),
            (lambda items: items.append(copy.deepcopy(items[0])), "candidate experiment addition path"),
            (lambda items: items[0].update(path="src/domain.c"), "candidate experiment addition path"),
            (lambda items: items[0].update(purpose="product runtime"), "candidate experiment addition purpose"),
            (lambda items: items[0].update(current_blob="0" * 40), "candidate experiment addition content changed"),
        ):
            with self.subTest(message=message):
                model = copy.deepcopy(self.model)
                mutate(model["source_observation"]["candidate_experiment_additions"])
                with self.assertRaisesRegex(ValueError, message):
                    gate.validate(model)

    def test_sdk_experiment_unknown_source_membership_is_rejected(self):
        original = gate.git_bytes
        def changed(root, *args):
            raw = original(root, *args)
            if args[:2] == ("ls-files", "--cached"):
                return raw + b"apps/sdk-template/unlisted.c\0"
            return raw
        with mock.patch.object(gate, "git_bytes", side_effect=changed):
            with self.assertRaisesRegex(ValueError, "reviewed source tree membership changed"):
                gate.validate(self.model)

    def test_historical_text_line_endings_are_canonicalized(self):
        commit = self.model["source_observation"]["commit"]
        path = "apps/controller_pc.c"
        self.assertEqual(gate.historical_blob(ROOT, commit, path), gate.blob(ROOT, path))

    def test_duplicate_json_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "duplicate.json"
            path.write_text('{"schema": 1, "schema": 1}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate JSON field"):
                gate.load_json(path)

    def test_nonfinite_json_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            for value in ("NaN", "Infinity", "-Infinity"):
                with self.subTest(value=value):
                    path = Path(temp) / "nonfinite.json"
                    path.write_text('{"value": ' + value + '}', encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "nonfinite JSON number"):
                        gate.load_json(path)

    def test_safe_path_rejects_noncanonical_and_escaping_paths(self):
        for value in ("/etc/passwd", "../outside", "docs/../README.md", "docs\\README.md", "./README.md", ""):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "path"):
                    gate.safe_path(ROOT, value)
        self.assertEqual(gate.safe_path(ROOT, "README.md"), (ROOT / "README.md").resolve())

    def test_c_lexer_ignores_comments_directives_and_strings(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "sample.h"
            path.write_text(
                '#define DECL(x) bool hidden(x);\n'
                '/* bool zarc_commented(void); */\n'
                'static const char *text = "bool zarc_fake(void);";\n'
                'bool zarc_real(const char *);\n', encoding="utf-8")
            declarations = gate.public_declarations(path)
            self.assertEqual(list(declarations), ["zarc_real"])
            self.assertEqual(declarations["zarc_real"]["line"], 4)

    def test_signature_shape_ignores_parameter_names_not_types(self):
        unnamed = gate.normalize_declaration("bool zarc_f(const char *, unsigned long)")
        named = gate.normalize_declaration("bool zarc_f(const char *text, unsigned long count)")
        wrong_type = gate.normalize_declaration("bool zarc_f(const char *, unsigned int)")
        self.assertEqual(gate.signature_shape(unnamed), gate.signature_shape(named))
        self.assertNotEqual(gate.signature_shape(unnamed), gate.signature_shape(wrong_type))

    def test_api_missing_symbol_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "public symbol inventory differs"):
            self.validate_api_record(lambda api: api["headers"][0]["symbols"].pop())

    def test_api_changed_declaration_is_rejected(self):
        def mutate(api):
            api["headers"][0]["symbols"][0]["declaration"] = "int " + api["headers"][0]["symbols"][0]["declaration"]
        with self.assertRaisesRegex(ValueError, "declaration differs"):
            self.validate_api_record(mutate)

    def test_api_token_boundaries_are_enforced(self):
        def mutate(api):
            symbol = api["headers"][0]["symbols"][0]
            symbol["declaration"] = symbol["declaration"].replace("size_t capacity", "size_t const capacity", 1)
        with self.assertRaisesRegex(ValueError, "declaration differs"):
            self.validate_api_record(mutate)

    def test_api_contract_field_is_required(self):
        with self.assertRaisesRegex(ValueError, "missing fields: ownership_lifetime"):
            self.validate_api_record(lambda api: api["headers"][0]["symbols"][0].pop("ownership_lifetime"))

    def test_api_unknown_field_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "unknown fields"):
            self.validate_api_record(lambda api: api["headers"][0]["symbols"][0].update(unexpected=True))

    def test_api_schema_and_count_mutations_are_rejected(self):
        mutations = (
            (lambda api: api.update(schema_version=2), "observed API identity"),
            (lambda api: api["counts"].update(symbols=111), "API inventory counts"),
            (lambda api: api.update(extra=True), "unknown fields"),
        )
        for mutate, message in mutations:
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    self.validate_api_record(mutate)

    def test_api_return_type_source_unit_and_refs_are_exact(self):
        mutations = (
            (lambda symbol: symbol.update(return_type="int"), "API return type"),
            (lambda symbol: symbol.update(source_unit="src/other.c"), "API source unit"),
            (lambda symbol: symbol.update(header_ref="../../include/zarc/advisory.h#L1"), "API header reference"),
            (lambda symbol: symbol.update(source_ref="../../src/advisory.c#L1"), "API source reference"),
        )
        for mutate, message in mutations:
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    self.validate_api_record(lambda api, mutate=mutate: mutate(api["headers"][0]["symbols"][0]))

    def test_api_evidence_vocabulary_and_test_consistency(self):
        def remove_test_evidence(symbol):
            symbol["tests"] = []
            symbol["evidence_class"].remove("CANDIDATE_TEST_REFERENCE")

        mutations = (
            (lambda symbol: symbol.update(evidence_class=["UNKNOWN"]), "unknown evidence class"),
            (lambda symbol: symbol.update(evidence_class=["OBSERVED_SOURCE", "GIT_BLOB_IDENTITY"]), "test evidence mismatch"),
            (remove_test_evidence, "missing verification gap"),
        )
        for mutate, message in mutations:
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    self.validate_api_record(lambda api, mutate=mutate: mutate(api["headers"][0]["symbols"][0]))

    def test_api_irrelevant_candidate_test_is_rejected(self):
        def mutate(api):
            symbol = next(symbol for header in api["headers"] for symbol in header["symbols"]
                          if symbol["name"] == "zarc_advisory_init")
            symbol["tests"].append("tests/connect_tests.c")
        with self.assertRaisesRegex(ValueError, "candidate test does not reach API symbol"):
            self.validate_api_record(mutate)

    def test_api_irrelevant_unit_test_is_rejected(self):
        def mutate(api):
            unit = next(unit for unit in api["units"] if unit["path"] == "src/advisory.c")
            unit["tests"].append("tests/connect_tests.c")
        with self.assertRaisesRegex(ValueError, "candidate test does not reach API unit"):
            self.validate_api_record(mutate)

    def test_api_component_wording_and_allocation_are_exact(self):
        def mutate(api):
            api["units"][0]["component"] = "C99"
        with self.assertRaisesRegex(ValueError, "API unit components"):
            self.validate_api_record(mutate)

    def test_api_markdown_drift_is_rejected(self):
        text = (ROOT / self.model["observed_api"]["markdown"]).read_text(encoding="utf-8")
        text = text.replace("include/zarc/runtime.h#L50", "include/zarc/runtime.h#L999", 1)
        with self.assertRaisesRegex(ValueError, "API Markdown symbol table"):
            self.validate_api_record(markdown_text=text)

    def test_api_markdown_requires_hardened_method(self):
        text = (ROOT / self.model["observed_api"]["markdown"]).read_text(encoding="utf-8")
        text = text.replace("full static/internal/cross-unit call graph", "a partial call graph", 1)
        with self.assertRaisesRegex(ValueError, "API Markdown validation method"):
            self.validate_api_record(markdown_text=text)

    def test_unknown_document_id_is_rejected(self):
        model = copy.deepcopy(self.model)
        model["documents"][0]["id"] = "UNKNOWN"
        with self.assertRaisesRegex(ValueError, "unknown or duplicate document"):
            self.validate_model(model)

    def test_duplicate_document_id_is_rejected(self):
        model = copy.deepcopy(self.model)
        model["documents"].append(copy.deepcopy(model["documents"][0]))
        with self.assertRaisesRegex(ValueError, "unknown or duplicate document"):
            self.validate_model(model)

    def test_exact_delta_finding_and_gate_sets_are_required(self):
        mutations = (
            (lambda model: model["open_deltas"].pop(), "open_deltas set"),
            (lambda model: model["review_findings"].pop(), "review_findings set"),
            (lambda model: model["admission_gates"].pop(), "admission gate state"),
        )
        for mutate, message in mutations:
            with self.subTest(message=message):
                model = copy.deepcopy(self.model)
                mutate(model)
                with self.assertRaisesRegex(ValueError, message):
                    self.validate_model(model)

    def test_unknown_allocation_identifiers_are_rejected(self):
        mutations = (
            (lambda model: model["packages"][0].update(id="WP99"), "unknown or duplicate package"),
            (lambda model: model["interfaces"][0].update(id="I99"), "unknown or duplicate interface coverage"),
            (lambda model: model["admission_gates"][0].update(id="A99"), "unknown or duplicate admission gate"),
            (lambda model: model["review_findings"][0]["components"].append("C99"), "unknown component"),
            (lambda model: model["review_findings"][0]["interfaces"].append("I99"), "unknown interface"),
            (lambda model: model["review_findings"][0]["gates"].append("A99"), "unknown gate"),
        )
        for mutate, message in mutations:
            with self.subTest(message=message):
                model = copy.deepcopy(self.model)
                mutate(model)
                with self.assertRaisesRegex(ValueError, message):
                    self.validate_model(model)

    def test_all_public_headers_have_declarations(self):
        for path in sorted((ROOT / "include/zarc").glob("*.h")):
            with self.subTest(header=path.name):
                self.assertTrue(gate.public_declarations(path))


def partition_tests(tests, index, count):
    """Select a deterministic, disjoint shard without dropping any test."""
    if not 1 <= count <= len(tests) or not 0 <= index < count:
        raise ValueError("invalid test shard")
    ordered = sorted(tests, key=lambda test: test.id())
    if len({test.id() for test in ordered}) != len(ordered):
        raise ValueError("duplicate discovered test identity")
    return ordered[index::count]


def discovered_tests(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from discovered_tests(test)
        else:
            yield test


class ArchitectureShardTests(unittest.TestCase):
    def test_partition_covers_every_test_exactly_once(self):
        tests = list(discovered_tests(
            unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])))
        for count in (1, 2, 3, len(tests)):
            ids = [test.id() for index in range(count)
                   for test in partition_tests(tests, index, count)]
            self.assertCountEqual(ids, [test.id() for test in tests])
            self.assertEqual(len(ids), len(set(ids)))
        for index, count in ((-1, 3), (3, 3), (0, 0), (0, len(tests) + 1)):
            with self.assertRaises(ValueError):
                partition_tests(tests, index, count)
        with self.assertRaises(ValueError):
            partition_tests([tests[0], tests[0]], 0, 1)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--shard":
        try:
            if len(sys.argv) != 4:
                raise ValueError("expected --shard INDEX COUNT")
            index, count = map(int, sys.argv[2:])
            tests = list(discovered_tests(
                unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])))
            selected = partition_tests(tests, index, count)
        except ValueError as error:
            sys.exit(str(error))
        print(f"Architecture contract shard {index + 1}/{count}: "
              f"{len(selected)} of {len(tests)} tests", flush=True)
        result = unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(selected))
        sys.exit(0 if result.wasSuccessful() else 1)
    unittest.main()
