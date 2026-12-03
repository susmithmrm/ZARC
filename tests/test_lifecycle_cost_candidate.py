# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / "tools/lifecycle_cost_candidate.py"
sys.path.insert(0, str(TOOL.parent))
from lifecycle_cost_candidate import CATEGORIES, WORKLOAD, evaluate, summarize_effort

HASH = "a" * 64
REV = "a" * 40


def effort():
    samples = []
    for i in range(-1, 2):
        def row(wall, output_bytes):
            return dict(wall_ns=wall, artifact_bytes=output_bytes, verdict="MATCHED_LOGICAL_FRAMES",
                        oracle_sha256=HASH)
        samples.append(dict(pair=i, warmup=i == -1,
                            order=["direct", "wrapper"] if i % 2 == 0 else ["wrapper", "direct"],
                            direct=row(30, 500), wrapper=row(32 if i == 0 else 31, 600)))
    return dict(schema=1, pairs=2, source_commit=REV, zephyr_commit=REV, oracle_sha256=HASH,
                identity=dict(native=HASH, host=HASH, manifest=HASH), workload=WORKLOAD, samples=samples,
                role="automated CI runner, not independent engineers", qualification_asserted=False,
                independent_review="OPEN", manual_effort="NOT MEASURED", setup_effort="NOT MEASURED",
                independent_supplier_baseline="OPEN", autosar_classic_baseline="OPEN")


def costs(fill=None):
    return dict(scope=dict(workload="Explicit synthetic costing fixture", horizon_months=12, units=10,
                           currency="EUR", baseline_configuration="TEST-BASE",
                           candidate_configuration="TEST-CANDIDATE"),
                costs={kind: {k: deepcopy(fill) for k in CATEGORIES} for kind in ("baseline", "candidate")})


def value(fixed=0, per_unit=0):
    return dict(fixed_minor=fixed, per_unit_minor=per_unit, basis="ASSUMPTION", reference="Test fixture")


class Costs(unittest.TestCase):
    def test_times_and_extra_bytes_are_not_cost_benefits(self):
        r = summarize_effort(effort(), HASH)
        self.assertEqual(r["paired_wrapper_minus_direct_wall_ns_median"], 1.5)
        self.assertEqual(r["paired_wrapper_minus_direct_artifact_bytes_median"], 100)
        self.assertFalse(r["cost_input_eligible"])
        bad = effort()
        bad["samples"][1]["wrapper"]["oracle_sha256"] = "b" * 64
        with self.assertRaises(ValueError):
            summarize_effort(bad, HASH)

    def test_missing_does_not_become_zero(self):
        r = evaluate(costs())
        self.assertEqual(len(r["missing_cost_categories"]), 18)
        self.assertIsNone(r["cost_estimates"])

    def test_break_even_and_negative_results(self):
        d = costs(value())
        d["costs"]["baseline"]["licenses"] = value(per_unit=30)
        d["costs"]["candidate"]["engineering"] = value(fixed=101, per_unit=10)
        r = evaluate(d)["cost_estimates"]
        self.assertEqual(r["candidate_minus_baseline_minor"], -99)
        self.assertEqual(r["break_even"], dict(direction="CANDIDATE_NO_MORE_EXPENSIVE_AT_OR_ABOVE", units=6))
        d["costs"]["baseline"], d["costs"]["candidate"] = d["costs"]["candidate"], d["costs"]["baseline"]
        r = evaluate(d)["cost_estimates"]
        self.assertEqual(r["candidate_minus_baseline_minor"], 99)
        self.assertEqual(r["break_even"], dict(direction="CANDIDATE_NO_MORE_EXPENSIVE_AT_OR_BELOW", units=5))

    def test_invalid_inputs_refused(self):
        d = costs()
        d["scope"]["units"] = True
        with self.assertRaises(ValueError):
            evaluate(d)
        d = costs(value())
        d["costs"]["candidate"]["field_cost"]["reference"] = ""
        with self.assertRaises(ValueError):
            evaluate(d)

    def test_actual_cli_separates_inputs(self):
        with tempfile.TemporaryDirectory() as work:
            a, b = [Path(work) / f"{n}.json" for n in ("effort", "costs")]
            a.write_text(json.dumps(effort()))
            b.write_text(json.dumps(costs()))
            c = subprocess.run([sys.executable, str(TOOL), str(a), str(b)], capture_output=True,
                               check=True, text=True)
            data = json.loads(c.stdout)
            self.assertFalse(data["automated_workflow_evidence"]["cost_input_eligible"])
            self.assertIsNone(data["lifecycle_cost_case"]["cost_estimates"])


if __name__ == "__main__":
    unittest.main()
