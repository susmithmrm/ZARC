import copy
import json
from pathlib import Path
import subprocess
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
        self.assertEqual([package["id"] for package in result["package_order"]],
                         ["sample_source", "thermal", "observer"])
        self.assertEqual(result["instance_packages"]["control"], {"id": "thermal", "version": "1.0.0"})
        self.assertEqual(len(result["bindings"]), 2)

    def test_schema_one(self):
        self.data["schema"] = 1
        self.data.pop("contracts")
        for package in self.data["packages"]:
            package.pop("placements")
            package.pop("dependencies")
        self.assertEqual(validate(self.data), {
            "node": "laboratory", "instances": 3, "declared_memory_bytes": 512,
            "declared_cpu_permille": 40, "resource_owners": {}, "admission": "none",
        })

    def test_permutation_does_not_change_plan(self):
        self.data["packages"][1]["dependencies"] = []
        self.data["packages"][2]["dependencies"].append({"id": "sample_source", "version": "1.0.0"})
        expected = json.dumps(validate(self.data))
        for key in ("packages", "instances", "bindings", "contracts"):
            self.data[key].reverse()
        for package in self.data["packages"]:
            package["ports"].reverse()
            package["dependencies"].reverse()
        self.assertEqual(json.dumps(validate(self.data)), expected)

    def test_cli_emits_resolved_plan(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "tools/compose.py"),
             str(ROOT / "examples/thermal/composition.json")],
            check=True, capture_output=True, text=True,
        )
        self.assertEqual(json.loads(result.stdout), validate(self.data))
        self.assertEqual(result.stderr, "")

    def test_invalid_contract_metadata(self):
        cases = (
            ("type", [], "unsupported type"),
            ("unit", "celsius", "unsupported unit"),
            ("min", -273151, "minimum"),
            ("max", -40001, "maximum"),
            ("max", 2**31, "maximum"),
            ("quality", "unknown", "unsupported quality"),
            ("clock", "wall", "unsupported clock"),
            ("max_age_ms", 0, "maximum age"),
            ("max_age_ms", True, "maximum age"),
        )
        for field, value, message in cases:
            with self.subTest(field=field, value=value):
                data = copy.deepcopy(self.data)
                data["contracts"][0][field] = value
                with self.assertRaisesRegex(CompositionError, message):
                    validate(data)

    def test_unsigned_unit_bounds(self):
        self.data["contracts"][1]["max"] = 1001
        with self.assertRaisesRegex(CompositionError, "maximum"):
            validate(self.data)

    def test_duplicate_contract(self):
        self.data["contracts"].append(copy.deepcopy(self.data["contracts"][0]))
        with self.assertRaisesRegex(CompositionError, "contracts: duplicate"):
            validate(self.data)

    def test_unavailable_contract(self):
        self.data["contracts"].pop()
        with self.assertRaisesRegex(CompositionError, "contract simulated_demand@1.0.0 unavailable"):
            validate(self.data)

    def test_dependency_requires_instantiated_exact_version(self):
        unused = copy.deepcopy(self.data["packages"][0])
        unused["version"] = "2.0.0"
        self.data["packages"].append(unused)
        self.data["packages"][1]["dependencies"][0]["version"] = "2.0.0"
        with self.assertRaisesRegex(CompositionError, "sample_source@2.0.0 not instantiated"):
            validate(self.data)

    def test_dependency_cycle(self):
        self.data["packages"][0]["dependencies"] = [{"id": "observer", "version": "1.0.0"}]
        with self.assertRaisesRegex(CompositionError, "package dependency cycle"):
            validate(self.data)

    def test_unsupported_placement(self):
        self.data["packages"][1]["placements"] = ["zone"]
        with self.assertRaisesRegex(CompositionError, "does not support node placement"):
            validate(self.data)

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

    def test_exact_budget_and_one_over(self):
        plan = validate(self.data)
        for field, measured in (("memory_bytes", "declared_memory_bytes"),
                                ("cpu_permille", "declared_cpu_permille")):
            data = copy.deepcopy(self.data)
            data["node"][field] = plan[measured]
            self.assertEqual(validate(data)[measured], plan[measured])
            data["node"][field] -= 1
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
        contract = copy.deepcopy(self.data["contracts"][0])
        contract["version"] = "2.0.0"
        self.data["contracts"].append(contract)
        self.data["packages"][1]["ports"][0]["version"] = "2.0.0"
        with self.assertRaisesRegex(CompositionError, "binding: incompatible contract"):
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
