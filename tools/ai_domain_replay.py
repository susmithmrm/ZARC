# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Replay boundary and degradation cases against the existing offline affine model."""
from fractions import Fraction as Q
import json

from ai_quantization_eval import TASK_MARGIN, convert, converted, digest, reference

CASES = (
    ("nominal", (3, 0), "GOOD", "REVIEW"),
    ("domain_edge", (-4, 4), "GOOD", "NO_REVIEW"),
    ("just_outside_domain", (Q(65, 16), 0), "GOOD", "FALLBACK_DOMAIN"),
    ("missing", None, "UNKNOWN", "FALLBACK_QUALITY"),
    ("degraded", (4, 0), "DEGRADED", "FALLBACK_QUALITY"),
    ("shifted_in_domain", (0, 4), "GOOD", "NO_REVIEW"),
    ("uncertain_near_threshold", (0, 0), "GOOD", "FALLBACK_UNCERTAIN"),
)


def classify(values, quality):
    if quality != "GOOD" or values is None:
        return "FALLBACK_QUALITY", None
    if len(values) != 2 or any(abs(x) > 4 for x in values):
        return "FALLBACK_DOMAIN", None
    score = converted(values, convert())
    if abs(score) <= TASK_MARGIN:
        return "FALLBACK_UNCERTAIN", score
    return ("REVIEW" if score > 0 else "NO_REVIEW"), score


def run():
    rows = []
    for case, values, quality, expected in CASES:
        disposition, score = classify(values, quality)
        ideal = reference(values) if score is not None else None
        rows.append({"case": case, "input": list(map(str, values)) if values else None,
                     "quality": quality, "expected": expected, "observed": disposition,
                     "model_evaluated": score is not None, "converted": str(score) if score is not None else None,
                     "absolute_error": str(abs(ideal - score)) if score is not None else None})
    return {"scenario_version": 1, "scenario_sha256": digest([
                [r[k] for k in ("case", "input", "quality", "expected")] for r in rows]),
            "scope": "SYNTHETIC_OFFLINE_HOST_FIXTURE", "qualification_asserted": False, "cases": rows,
            "fallback_count": sum(r["observed"].startswith("FALLBACK_") for r in rows),
            "fixture_passed": all(r["expected"] == r["observed"] for r in rows)}


if __name__ == "__main__":
    report = run()
    print(json.dumps(report, sort_keys=True, indent=2))
    raise SystemExit(0 if report["fixture_passed"] else 1)
