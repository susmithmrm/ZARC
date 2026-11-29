# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from wp01_components import compose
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

    def test_invalid_compositions(self):
        for label, mutate in (
            ("duplicate identity", lambda p,a: p.append(copy.deepcopy(p[0]))),
            ("missing dependency", lambda p,a: p.pop(0)),
            ("cycle", lambda p,a: p[0]["dependencies"].append(
                {"id": "sample_view", "interface_release": "1.0.0"})),
            ("version mismatch", lambda p,a: p[0]["ports"][0].update(version="2.0.0")),
            ("type mismatch", lambda p,a: p[0]["ports"][0].update(type="bool")),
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


if __name__ == "__main__":
    unittest.main()
