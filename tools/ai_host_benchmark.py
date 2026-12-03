# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Measure the checked-in synthetic affine workload on the current Python host."""
import argparse
import json
import platform
from statistics import median
import time
import tracemalloc

from ai_quantization_eval import DATA, convert, converted, evaluate


def benchmark(batches=20):
    if type(batches) is not int or not 3 <= batches <= 100:
        raise ValueError("use 3 to 100 batches")
    proof = evaluate()
    if not proof["fixture_passed"]:
        raise ValueError("functional fixture failed")
    model = convert()

    def batch():
        return tuple(converted(x, model) for x in DATA)

    expected = tuple(row["converted"] for row in proof["cases"])
    for _ in range(3):
        if tuple(map(str, batch())) != expected:
            raise ValueError("warm-up did not match verified outputs")
    times = []
    for _ in range(batches):
        start = time.perf_counter_ns()
        scores = batch()
        wall = time.perf_counter_ns() - start
        if wall <= 0 or tuple(map(str, scores)) != expected:
            raise ValueError("invalid timed sample")
        times.append(wall)

    if tracemalloc.is_tracing():
        raise ValueError("memory measurement requires a fresh tracer")
    tracemalloc.start()
    try:
        monitored = batch()
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    if tuple(map(str, monitored)) != expected:
        raise ValueError("memory sample differed from verified outputs")
    return {"scope": "SYNTHETIC_OFFLINE_HOST_FIXTURE", "provider": platform.python_implementation(),
            "provider_version": platform.python_version(), "platform": platform.platform(),
            "model_sha256": proof["model_sha256"], "dataset_sha256": proof["dataset_sha256"],
            "observations_per_batch": len(DATA), "wall_ns_per_batch": times,
            "wall_ns_median": median(times), "wall_ns_min": min(times), "wall_ns_max": max(times),
            "traced_python_allocation_peak_bytes_separate_batch": peak,
            "numeric_failures": proof["numeric_failures"], "task_mismatches": proof["task_mismatches"],
            "outside_margin": proof["task_points_outside_margin"],
            "inside_margin": proof["task_points_inside_margin"],
            "energy_per_inference": None, "mlperf_submission": False, "qualification_asserted": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batches", type=int, default=20)
    args = parser.parse_args()
    try:
        print(json.dumps(benchmark(args.batches), sort_keys=True, indent=2))
    except ValueError as exc:
        parser.exit(2, str(exc) + "\n")


if __name__ == "__main__":
    main()
