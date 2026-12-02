import copy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from compose import CompositionError, validate, unique_object

class CompositionTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "examples/thermal/composition.json").read_text())

    def test_valid(self):
        result = validate(self.data)
        self.assertEqual(result["instances"], 3)
        self.assertEqual(result["declared_memory_bytes"], 512)
        self.assertEqual(result["declared_cpu_permille"], 40)
        self.assertEqual(result["admission"], "none")

    def test_missing_package(self):
        self.data["instances"][0]["version"] = "2.0.0"
        with self.assertRaises(CompositionError):
            validate(self.data)

    def test_budget(self):
        for field in ("memory_bytes", "cpu_permille"):
            data = copy.deepcopy(self.data)
            data["node"][field] = 1
            with self.assertRaises(CompositionError):
                validate(data)

    def test_duplicate_instance(self):
        self.data["instances"].append(copy.deepcopy(self.data["instances"][0]))
        with self.assertRaises(CompositionError):
            validate(self.data)

    def test_resource_ownership(self):
        self.data["node"]["resources"] = ["test_resource"]
        with self.assertRaises(CompositionError):
            validate(self.data)
        self.data["instances"][0]["owns"] = ["test_resource"]
        self.assertEqual(validate(self.data)["resource_owners"]["test_resource"], "source")
        self.data["instances"][1]["owns"] = ["test_resource"]
        with self.assertRaises(CompositionError):
            validate(self.data)

    def test_unbound(self):
        self.data["bindings"].pop()
        with self.assertRaises(CompositionError):
            validate(self.data)

    def test_duplicate_producer(self):
        self.data["bindings"].append(copy.deepcopy(self.data["bindings"][0]))
        with self.assertRaises(CompositionError):
            validate(self.data)

    def test_incompatible_contract(self):
        self.data["packages"][1]["ports"][0]["version"] = "2.0.0"
        with self.assertRaises(CompositionError):
            validate(self.data)

    def test_direction(self):
        self.data["bindings"][0]["source"] = {"instance": "control", "port": "temperature"}
        with self.assertRaises(CompositionError):
            validate(self.data)

    def test_boolean_budget(self):
        self.data["packages"][0]["memory_bytes"] = True
        with self.assertRaises(CompositionError):
            validate(self.data)

    def test_duplicate_json_key(self):
        with self.assertRaises(CompositionError):
            json.loads('{"id": 1, "id": 2}', object_pairs_hook=unique_object)

if __name__ == "__main__":
    unittest.main()
