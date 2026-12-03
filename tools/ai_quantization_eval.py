# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Evaluate one benign toy affine model in exact rational and signed int8 arithmetic."""
import argparse
from fractions import Fraction as Q
import hashlib
from itertools import product
import json

WEIGHTS = (Q("0.3"), Q("-0.2"))
BIAS = Q("0.125")
X_SCALE = Q(1, 8)
W_SCALE = Q(1, 32)
ACC_SCALE = X_SCALE * W_SCALE
# Pinned designed evaluation points; no training or real data are involved.
GRID = tuple(map(Q, ("-4", "-1.5625", "-0.0625", "0", "0.0625", "1.6875", "4")))
DATA = tuple(product(GRID, repeat=2))
ERROR_LIMIT = Q(1, 5)
TASK_MARGIN = ERROR_LIMIT


def digest(obj):
    serialized = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(serialized.encode("ascii")).hexdigest()


def nearest_away(value):
    sign = -1 if value < 0 else 1
    absolute = abs(value)
    return sign * ((2 * absolute.numerator + absolute.denominator) // (2 * absolute.denominator))


def int8(value, scale):
    rounded = nearest_away(value / scale)
    if not -128 <= rounded <= 127:
        raise ValueError("outside admitted int8 fixture range; no silent saturation")
    return rounded


def convert():
    return tuple(int8(w, W_SCALE) for w in WEIGHTS), nearest_away(BIAS / ACC_SCALE)


def reference(values):
    return sum((w * x for w, x in zip(WEIGHTS, values, strict=True)), BIAS)


def converted(values, model):
    weights, bias = model
    if len(weights) != 2 or not all(type(w) is int and -128 <= w <= 127 for w in weights):
        raise ValueError("invalid int8 model weights")
    if type(bias) is not int or not -(2**31) <= bias < 2**31:
        raise ValueError("invalid int32 model bias")
    inputs = tuple(int8(x, X_SCALE) for x in values)
    acc = sum((x * w for x, w in zip(inputs, weights, strict=True)), bias)
    if not -(2**31) <= acc < 2**31:
        raise ValueError("int32 accumulator overflow")
    return acc * ACC_SCALE


def evaluate(model=None):
    if model is None:
        model = convert()
    rows = []
    for values in DATA:
        original, quantized = reference(values), converted(values, model)
        error = abs(original - quantized)
        decision_assessable = abs(original) > TASK_MARGIN
        rows.append({"inputs": [str(x) for x in values], "reference": str(original),
                     "converted": str(quantized), "absolute_error": str(error),
                     "numerically_within_fixture_limit": error <= ERROR_LIMIT,
                     "reference_review_label": original >= 0,
                     "converted_review_label": quantized >= 0,
                     "outside_task_margin": decision_assessable,
                     "task_mismatch": decision_assessable and (original >= 0) != (quantized >= 0)})
    spec = {"weights": [str(w) for w in WEIGHTS], "bias": str(BIAS), "input_scale": str(X_SCALE),
            "weight_scale": str(W_SCALE), "quantized_weights": list(model[0]), "quantized_bias": model[1],
            "rounding": "nearest, ties away from zero", "saturation": "refuse out-of-range"}
    in_scope = sum(r["outside_task_margin"] for r in rows)
    task_mismatches = sum(r["task_mismatch"] for r in rows)
    numeric_failures = sum(not r["numerically_within_fixture_limit"] for r in rows)
    return {"schema": 1, "scope": "SYNTHETIC_OFFLINE_HOST_FIXTURE", "model": spec,
            "model_sha256": digest(spec), "dataset_sha256": digest([r["inputs"] for r in rows]),
            "numeric_fixture_limit": str(ERROR_LIMIT), "task_ambiguity_margin": str(TASK_MARGIN),
            "max_absolute_error": str(max(Q(r["absolute_error"]) for r in rows)),
            "numeric_failures": numeric_failures, "task_points_outside_margin": in_scope,
            "task_points_inside_margin": len(rows) - in_scope, "task_mismatches": task_mismatches,
            "fixture_passed": bool(in_scope and not (numeric_failures or task_mismatches)),
            "independent_review": "OPEN", "qualification_asserted": False, "cases": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    evidence = evaluate()
    print(json.dumps(evidence, indent=2, sort_keys=True))
    return 0 if evidence["fixture_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
