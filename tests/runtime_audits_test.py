# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import lock_path_audit as locks
import instrumentation_overhead as overhead


def lock_fixture():
    return {"schema": 1, "commit": "a" * 40, "configuration": "synthetic",
            "contention_ref": "fixture",
            "locks": [{"id": name, "rank": rank, "hold_limit_us": 10,
                       "blocking_limit_us": 5, "priority_control": "fixture",
                       "allocation_ref": "fixture"} for rank, name in enumerate(("a", "b"))],
            "paths": [{"id": "p", "source_ref": "fixture", "operations": [
                {"kind": kind, "lock": name} for kind, name in
                (("ACQUIRE", "a"), ("ACQUIRE", "b"), ("RELEASE", "b"), ("RELEASE", "a"))]}],
            "observations": [{"lock": name, "samples": 1, "max_hold_us": 9,
                              "max_blocking_us": 4, "uncertainty_us": 1,
                              "raw_ref": "fixture"} for name in ("a", "b")]}


def overhead_fixture():
    def row(flag, raw, value):
        return {"schema": 1, "commit": "a" * 40, "configuration": "fixture",
                "hardware": "fixture", "toolchain": "fixture", "workload": "fixture",
                "measurement_method": "fixture", "duration_us": 100, "build_pair_ref": "fixture",
                "tracing_enabled": flag, "image_sha256": overhead.digest(raw),
                "measurements": {name: {"value": value, "uncertainty": 1, "raw_ref": "fixture"}
                                 for name in overhead.METRICS}}
    return row(False, b"off", 10), row(True, b"on", 11), b"off", b"on"


class RuntimeAuditTests(unittest.TestCase):
    def test_lock_boundary_and_nonapproval(self):
        result = locks.audit(lock_fixture())
        self.assertTrue(result["within_declared_scope"])
        self.assertFalse(result["approval_asserted"])

    def test_lock_order_wait_and_boundaries(self):
        for mutate in (
            lambda p: p["paths"][0]["operations"].reverse(),
            lambda p: p["paths"][0]["operations"].insert(1, {"kind": "IO_WAIT", "lock": None}),
            lambda p: p["paths"][0]["operations"].insert(1, {"kind": "REMOTE_WAIT", "lock": None}),
            lambda p: p["paths"][0]["operations"].pop(),
            lambda p: p["observations"][0].update(max_hold_us=10),
            lambda p: p["observations"][0].update(max_blocking_us=5),
            lambda p: p["observations"].pop(),
        ):
            plan = lock_fixture()
            mutate(plan)
            self.assertFalse(locks.audit(plan)["within_declared_scope"])

    def test_lock_invalid_and_empty_inventory(self):
        for mutate in (
            lambda p: p["locks"][1].update(rank=0),
            lambda p: p["observations"][0].update(samples=True),
            lambda p: p["paths"][0]["operations"][0].update(lock="missing"),
        ):
            plan = lock_fixture()
            mutate(plan)
            with self.assertRaises(ValueError):
                locks.audit(plan)
        plan = lock_fixture()
        plan.update(locks=[], observations=[], paths=[{"id": "p", "source_ref": "fixture", "operations": []}])
        self.assertFalse(locks.audit(plan)["within_declared_scope"])

    def test_instrumentation_delta_uncertainty_and_negative(self):
        off, on, a, b = overhead_fixture()
        result = overhead.audit(off, on, a, b)
        self.assertEqual(result["metrics"]["latency_us"]["delta_bounds"], [-1, 3])
        self.assertEqual(result["metrics"]["latency_us"]["overhead_basis_points_floor"], 1000)
        self.assertFalse(result["approval_asserted"])
        on["measurements"]["ram_bytes"]["value"] = 9
        off["measurements"]["collection_bytes_per_second"]["value"] = 0
        result = overhead.audit(off, on, a, b)
        self.assertEqual(result["metrics"]["ram_bytes"]["delta"], -1)
        self.assertIsNone(result["metrics"]["collection_bytes_per_second"]["overhead_basis_points_floor"])

    def test_instrumentation_reject_incompatible_inputs(self):
        for mutate in (
            lambda x,y: y.update(workload="different"),
            lambda x,y: y.update(tracing_enabled=False),
            lambda x,y: y.update(image_sha256=x["image_sha256"]),
            lambda x,y: y["measurements"].pop("ram_bytes"),
            lambda x,y: y["measurements"]["cpu_permille"].update(value=1001),
            lambda x,y: y["measurements"]["latency_us"].update(value=True),
        ):
            off, on, a, b = overhead_fixture()
            mutate(off, on)
            with self.assertRaises(ValueError):
                overhead.audit(off, on, a, b)
        off, on, a, b = overhead_fixture()
        on["image_sha256"] = off["image_sha256"]
        with self.assertRaisesRegex(ValueError, "identical instrumented image"):
            overhead.audit(off, on, a, a)


if __name__ == "__main__":
    unittest.main()
