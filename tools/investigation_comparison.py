# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Compare two local, authorized synthetic investigation workflows."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from statistics import median_low
from time import perf_counter_ns

from incident_regression import ALLOWED, reproduce
from lab_recording import PROVIDER, load, require, validate
from reference_lab import run, verify_oracle

PURPOSE = "synthetic-thermal-investigation"
GUIDE = "thermal-stale-checklist-v1"
PACKAGER = "thermal-fixed-v1"
CHECKLIST = ("now_ms", "measured_ms", "input_quality", "fault")
PAIRS = 6


def checklist(rows):
    missing = [key for key in CHECKLIST if any(key not in row for row in rows)]
    stale_indices = []
    if not missing:
        stale_indices = [i for i, row in enumerate(rows)
                         if row["input_quality"] == 1 and row["fault"] == 7
                         and row["now_ms"] - row["measured_ms"] > 20]
    # Predeclared benign signature: age exceeds 20 logical ms at generation 3
    # and the stale code is still observed at generation 4.
    matched = len(rows) == 5 and stale_indices == [3] and rows[4]["fault"] == 7
    return {"scenario": "stale" if matched else None, "missing_fields": sorted(missing),
            "disposition": "MATCHED_STALE_CHECKLIST" if matched else "UNRESOLVED"}


def package(rows, fields):
    report = reproduce({"incident_id": "synthetic-thermal", "observations": rows}, fields)
    return {key: report[key] for key in ("scenario", "missing_fields", "disposition")}


def compare(record, purpose, fields):
    require(purpose == PURPOSE, "unapproved investigation purpose")
    require(type(fields) is list and 0 < len(fields) <= len(ALLOWED)
            and all(type(key) is str and key in ALLOWED for key in fields)
            and len(set(fields)) == len(fields), "unapproved investigation fields")
    validate(record)
    require(record["provider"] == PROVIDER, "native C reference only")
    verify_oracle(record["frames"], record["scenario"])
    # Both workflow paths see only the identical explicit projection. Neither
    # is given the recorded scenario label or production data.
    rows = [{key: row[key] for key in fields} for row in record["frames"]]
    inputs = json.dumps(rows, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")
    paths = {GUIDE: lambda: checklist(rows), PACKAGER: lambda: package(rows, fields)}
    samples = {key: [] for key in paths}
    results = {}
    for pair in range(PAIRS):
        order = tuple(paths)
        for key in (order if pair % 2 == 0 else order[::-1]):
            start = perf_counter_ns()
            result = paths[key]()
            samples[key].append(perf_counter_ns() - start)
            require(key not in results or result == results[key], "workflow changed across pairs")
            results[key] = result
    key_fields = tuple(sorted(ALLOWED))
    return {"schema": 1, "purpose": PURPOSE, "approved_fields": sorted(fields),
            "approved_projection_sha256": sha256(inputs).hexdigest(),
            "observations": len(rows),
            "source_commit": record["source_commit"], "binary_sha256": record["binary_sha256"],
            "withheld_fields": [key for key in key_fields if key not in fields],
            "comparison": {key: {**results[key], "elapsed_ns": samples[key],
                                 "median_low_ns": median_low(samples[key])} for key in paths},
            "timing_scope": "paired local scripted classification only; no human or productivity inference",
            "qualification_asserted": False}


def confirm_replay(record, report, binary):
    verdict = report["comparison"][PACKAGER]["scenario"]
    if verdict is None:
        return {"status": "UNRESOLVED"}
    replay = run(binary, verdict)
    require(all(replay[key] == record[key] for key in ("source_commit", "binary_sha256", "frames")),
            "replayed evidence differs from retained trace or exact build")
    return {"status": "EXACT_LOCAL_REPLAY", "scenario": verdict}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", type=Path)
    parser.add_argument("binary", type=Path)
    parser.add_argument("--purpose", required=True, choices=[PURPOSE])
    parser.add_argument("--approve-field", action="append", required=True, choices=sorted(ALLOWED))
    args = parser.parse_args()
    record = load(args.recording)
    report = compare(record, args.purpose, args.approve_field)
    report["replay"] = confirm_replay(record, report, args.binary)
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
