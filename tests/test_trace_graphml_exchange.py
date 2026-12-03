# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from trace_graphml_exchange import PROFILE, from_graphml, to_graphml


def fixture():
    return {"profile": PROFILE, "source_commit": "a" * 40,
            "nodes": [{"id": "T-ID", "kind": "TEST", "version": "2.0", "verdict": "FAILED",
                       "content_sha256": "NONE"},
                      {"id": "ZARC-REQ", "kind": "REQUIREMENT", "version": "1.0", "verdict": "OPEN",
                       "content_sha256": "NONE"}],
            "edges": [{"id": "V-TRACE", "source": "T-ID", "target": "ZARC-REQ", "relation": "VERIFIES"}]}


class TraceGraphMLTests(unittest.TestCase):
    def test_exact_native_roundtrip_keeps_failed_test(self):
        data = fixture()
        self.assertEqual(from_graphml(to_graphml(data)),
                         {"graph": data, "unsupported_fields": [], "approval_inferred": False})

    def test_invalid_relation_targets_are_refused(self):
        f = fixture()
        f["edges"][0]["relation"] = "RECORDS"
        with self.assertRaisesRegex(ValueError, "semantic type"):
            to_graphml(f)

    def test_duplicate_ids_and_wrong_provenance(self):
        f = fixture()
        f["nodes"].append(f["nodes"][0])
        with self.assertRaisesRegex(ValueError, "node identity"):
            to_graphml(f)
        f = fixture()
        f["nodes"][0]["content_sha256"] = "a" * 64
        with self.assertRaisesRegex(ValueError, "content digest"):
            to_graphml(f)

    def test_unknown_optional_field_is_reported(self):
        payload = to_graphml(fixture()).replace(
            b"<graph id=", b'<key id="extra" for="edge" attr.name="notes" attr.type="string"/><graph id=')
        payload = payload.replace(
            b"</edge>", b'<data key="extra">not representable in V1</data></edge>')
        report = from_graphml(payload)
        self.assertEqual(report["graph"], fixture())
        self.assertEqual(report["unsupported_fields"], [{"scope": "edge", "field": "notes", "type": "string",
                                                         "locations": ["V-TRACE"]}])

    def test_entity_nested_or_duplicate_fields_are_refused(self):
        payload = to_graphml(fixture())
        with self.assertRaisesRegex(ValueError, "markup declaration"):
            from_graphml(payload.replace(b"<graphml ", b"<!DOCTYPE graphml><graphml "))
        with self.assertRaisesRegex(ValueError, "nested graph"):
            from_graphml(payload.replace(b"</node>", b"<graph/></node>", 1))
        with self.assertRaisesRegex(ValueError, "duplication"):
            from_graphml(payload.replace(b"</node>", b'<data key="node_kind">TEST</data></node>', 1))


if __name__ == "__main__":
    unittest.main()
