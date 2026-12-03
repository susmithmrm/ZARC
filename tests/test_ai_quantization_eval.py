# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from fractions import Fraction as Q
import json
from pathlib import Path
import sys
import unittest
from contextlib import redirect_stdout
from io import StringIO

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from ai_quantization_eval import X_SCALE, convert, converted, evaluate, int8, main


class Quantization(unittest.TestCase):
    def test_numeric_and_task_are_separate(self):
        report = evaluate()
        self.assertTrue(report["fixture_passed"])
        self.assertEqual(len(report["cases"]), 49)
        self.assertGreater(report["task_points_inside_margin"], 0)
        self.assertGreater(report["task_points_outside_margin"], 0)
        self.assertEqual(report["numeric_failures"], 0)
        self.assertEqual(report["task_mismatches"], 0)
        self.assertFalse(report["qualification_asserted"])
        self.assertEqual(report, evaluate())

    def test_rounding_and_range_edges(self):
        self.assertEqual((int8(Q(1, 16), X_SCALE), int8(Q(-1, 16), X_SCALE)), (1, -1))
        self.assertEqual((int8(Q(-16), X_SCALE), int8(Q(127, 8), X_SCALE)), (-128, 127))
        with self.assertRaises(ValueError):
            int8(Q(16), X_SCALE)
        with self.assertRaises(ValueError):
            converted((Q(4), Q(4)), ((127, 127), 2**31 - 1))

    def test_outside_tolerance_fails(self):
        weights, bias = convert()
        bad = evaluate(((weights[0] + 8, weights[1]), bias))
        self.assertFalse(bad["fixture_passed"])
        self.assertGreater(bad["numeric_failures"], 0)
        self.assertGreater(bad["task_mismatches"], 0)
        self.assertNotEqual(bad["model_sha256"], evaluate()["model_sha256"])

    def test_cli_prints_evidence(self):
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(), 0)
        self.assertEqual(json.loads(out.getvalue()), evaluate())


if __name__ == "__main__":
    unittest.main()
