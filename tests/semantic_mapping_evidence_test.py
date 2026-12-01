"""Synthetic semantic catalog fixtures, not a physical peer or protocol test."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from semantic_mapping_evidence import audit, PROFILE


def raw(value):
    return json.dumps(value, sort_keys=True).encode("utf-8")


def sha(value):
    return hashlib.sha256(value).hexdigest()


def fixture():
    field = dict(id="old.signal", kind="SIGNAL", type="INT32", unit="fixture-unit",
                 scale={"numerator": 1, "denominator": 2},
                 offset={"numerator": 0, "denominator": 1},
                 direction="SOURCE_TO_SINK", quality="VALIDITY_EXPLICIT",
                 authority="OBSERVATION_ONLY", initial=0, invalid=-1)
    source = dict(schema=1, profile=PROFILE, version="fixture-v1", fields=[field])
    target = copy.deepcopy(source)
    target["version"] = "fixture-v2"
    target["fields"][0].update(id="new.signal", scale={"numerator": 2, "denominator": 4})
    plan = dict(schema=1, status="CANDIDATE_NOT_ACCEPTED", profile=PROFILE,
                source_version=source["version"], target_version=target["version"],
                format_ref="synthetic normalized catalog", rights_ref="synthetic only",
                limitations=["No external format or runtime integration"],
                mappings=[dict(source="old.signal", target="new.signal", disposition="MAP",
                               rationale="synthetic explicit alias")])
    return plan, source, target


def compare(plan, source, target):
    a, b = raw(source), raw(target)
    return audit(dict(plan, source_sha256=sha(a), target_sha256=sha(b)), a, b)


class SemanticMappingTests(unittest.TestCase):
    def test_exact_rational_equivalence_is_not_admission(self):
        plan, source, target = fixture()
        result = compare(plan, source, target)
        self.assertTrue(result["declared_catalog_equivalent"])
        self.assertFalse(result["unattended_admission"])
        self.assertFalse(result["runtime_write_performed"])
        self.assertFalse(result["independent_peer_verified"])

    def test_every_semantic_difference_is_reported(self):
        for key, value in (
            ("unit", "different"), ("kind", "EVENT"),
            ("scale", {"numerator": 1, "denominator": 3}),
            ("offset", {"numerator": 1, "denominator": 1}),
            ("direction", "SINK_TO_SOURCE"), ("initial", 5), ("invalid", None),
        ):
            plan, source, target = fixture()
            target["fields"][0][key] = value
            result = compare(plan, source, target)
            self.assertFalse(result["declared_catalog_equivalent"])
            self.assertIn(key, result["mappings"][0]["differing_fields"])

    def test_explicit_unsupported_and_unknown_targets(self):
        plan, source, target = fixture()
        plan["mappings"][0].update(target=None, disposition="UNSUPPORTED")
        result = compare(plan, source, target)
        self.assertEqual(result["mappings"][0]["state"], "UNSUPPORTED")
        self.assertEqual(result["unmapped_target_fields"], ["new.signal"])
        plan["mappings"] = []
        self.assertEqual(compare(plan, source, target)["mappings"][0]["state"], "UNMAPPED")

    def test_reject_ambiguous_mappings_and_invalid_contracts(self):
        for mutate in (
            lambda p,s,t: p.update(status="ACCEPTED"),
            lambda p,s,t: t.update(version="unknown"),
            lambda p,s,t: t["fields"][0].update(authority="CONTROL"),
            lambda p,s,t: t["fields"][0].update(quality="UNSPECIFIED"),
            lambda p,s,t: t["fields"][0].update(initial=True),
            lambda p,s,t: t["fields"][0].update(invalid=0),
            lambda p,s,t: t["fields"][0].update(scale={"numerator":1,"denominator":0}),
            lambda p,s,t: t["fields"].append(copy.deepcopy(t["fields"][0])),
            lambda p,s,t: p["mappings"][0].update(target="missing"),
            lambda p,s,t: s["fields"].append(dict(s["fields"][0], id="old.other")),
        ):
            plan, source, target = fixture()
            mutate(plan, source, target)
            # The last case intentionally adds a second source mapped to an already used target.
            if len(source["fields"]) == 2:
                plan["mappings"].append(dict(plan["mappings"][0], source="old.other"))
            with self.assertRaises(ValueError):
                compare(plan, source, target)

    def test_exact_artifact_binding(self):
        plan, source, target = fixture()
        a,b = raw(source),raw(target)
        plan.update(source_sha256=sha(a), target_sha256=sha(b))
        with self.assertRaisesRegex(ValueError, "digest"):
            audit(plan, a, b+b" ")


if __name__ == "__main__":
    unittest.main()
