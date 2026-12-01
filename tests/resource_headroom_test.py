# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from resource_headroom import evaluate, evaluate_files

ARTIFACTS = (b"fixture image", b"fixture map", b"fixture watermarks")


def fixture():
    firmware, link_map, high_water = (hashlib.sha256(raw).hexdigest() for raw in ARTIFACTS)
    return {
        "schema": 1, "profile": "G1-C-LAB", "configuration": "synthetic", "target": "fixture",
        "firmware_sha256": firmware, "linker_map_sha256": link_map,
        "runtime_high_water_sha256": high_water,
        "accounting_assumptions": ["Synthetic disjoint categories; no target evidence."],
        "flash": {"budget_bytes": 1000, "linked_image_bytes": 700, "additional_reserved_bytes": 100},
        "ram": {"budget_bytes": 1000, "static_excluding_stack_pool_bytes": 400,
                "additional_reserved_bytes": 100, "allocated_stack_bytes": 200,
                "allocated_pool_bytes": 100, "observed_stack_high_water_bytes": 199,
                "observed_pool_high_water_bytes": 100},
    }


class ResourceHeadroomTests(unittest.TestCase):
    def test_exact_boundary_and_no_acceptance(self):
        report = evaluate(fixture(), *ARTIFACTS)
        self.assertEqual(report["status"], "RECORDED_NOT_ACCEPTED")
        self.assertEqual(report["flash"]["remaining_bytes"], 200)
        self.assertEqual(report["ram"]["remaining_bytes"], 200)
        self.assertTrue(report["within_declared_allocations"])
        self.assertFalse(report["approval_asserted"])

    def test_one_byte_over_each_limit_and_exceeded_high_water(self):
        for region, field in (("flash", "linked_image_bytes"),
                              ("ram", "static_excluding_stack_pool_bytes")):
            plan = fixture()
            plan[region][field] += 1
            self.assertFalse(evaluate(plan, *ARTIFACTS)["within_declared_allocations"])
        for field in ("observed_stack_high_water_bytes", "observed_pool_high_water_bytes"):
            plan = fixture()
            plan["ram"][field] = 201 if "stack" in field else 101
            self.assertFalse(evaluate(plan, *ARTIFACTS)["within_declared_allocations"])
        plan = fixture()
        plan["flash"]["linked_image_bytes"] = 2000
        self.assertLess(evaluate(plan, *ARTIFACTS)["flash"]["remaining_bytes"], 0)

    def test_malformed_and_nonapplicable_inputs(self):
        for mutate in (
            lambda p: p.update(schema=True),
            lambda p: p.update(profile="native-sim-companion"),
            lambda p: p.update(accounting_assumptions=[]),
            lambda p: p["flash"].update(budget_bytes=0),
            lambda p: p["flash"].update(linked_image_bytes=True),
            lambda p: p["ram"].update(allocated_stack_bytes=-1),
            lambda p: p["ram"].update(allocated_pool_bytes=1.5),
            lambda p: p["ram"].pop("additional_reserved_bytes"),
            lambda p: p["ram"].update(unexpected=1),
            lambda p: p.update(firmware_sha256="0" * 64),
        ):
            plan = copy.deepcopy(fixture())
            mutate(plan)
            with self.assertRaises(ValueError):
                evaluate(plan, *ARTIFACTS)
        with self.assertRaises(ValueError):
            evaluate(fixture(), ARTIFACTS[0], b"", ARTIFACTS[2])

    def test_exact_snapshot_binding(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            paths = [root / name for name in ("plan.json", "image.bin", "link.map", "watermarks.json")]
            raw = json.dumps(fixture()).encode()
            paths[0].write_bytes(raw)
            for path, data in zip(paths[1:], ARTIFACTS):
                path.write_bytes(data)
            report = evaluate_files(*paths)
            self.assertEqual(report["plan_sha256"], hashlib.sha256(raw).hexdigest())
            paths[2].write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "artifact identity mismatch"):
                evaluate_files(*paths)


if __name__ == "__main__":
    unittest.main()
