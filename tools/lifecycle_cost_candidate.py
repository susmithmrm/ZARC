# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Separate retained automated workflow measurements from lifecycle cost assumptions."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from statistics import median
import sys

MAX_BYTES = 65536
MAX_MINOR = 10**12
CATEGORIES = ("licenses", "engineering", "hardware_bom", "integration",
              "validation_qualification", "migration", "manufacturing",
              "maintenance_support", "field_cost")
SCOPES = {"workload", "horizon_months", "units", "currency", "baseline_configuration",
          "candidate_configuration"}
CELLS = {"fixed_minor", "per_unit_minor", "basis", "reference"}
WORKLOAD = "Repeated native simulation of four fixed scenarios and exact host oracle"
COMMIT = re.compile(r"[0-9a-f]{40}\Z")
SHA256 = re.compile(r"[0-9a-f]{64}\Z")
CURRENCY = re.compile(r"[A-Z]{3}\Z")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def pattern(value, regex):
    return type(value) is str and regex.fullmatch(value) is not None


def fields(obj, keys):
    return type(obj) is dict and obj.keys() == keys


def integer(value, lo, hi):
    return type(value) is int and lo <= value <= hi


def bounded_text(value):
    return type(value) is str and 0 < len(value.strip()) <= 160


def summarize_effort(record, report_sha256):
    require(type(record) is dict and type(record.get("schema")) is int and record["schema"] == 1
            and record.get("workload") == WORKLOAD
            and record.get("role") == "automated CI runner, not independent engineers"
            and record.get("qualification_asserted") is False
            and record.get("independent_review") == "OPEN"
            and record.get("manual_effort") == record.get("setup_effort") == "NOT MEASURED"
            and record.get("independent_supplier_baseline") == record.get("autosar_classic_baseline") == "OPEN",
            "unsupported or promoted source report")
    require(pattern(record.get("source_commit"), COMMIT) and pattern(record.get("zephyr_commit"), COMMIT)
            and pattern(record.get("oracle_sha256"), SHA256) and pattern(report_sha256, SHA256),
            "missing source, oracle or report identity")
    ids = record.get("identity")
    require(fields(ids, {"native", "host", "manifest"})
            and all(pattern(h, SHA256) for h in ids.values()), "invalid provider identity")
    n, samples = record.get("pairs"), record.get("samples")
    require(integer(n, 2, 20) and type(samples) is list and len(samples) == n + 1,
            "invalid paired sample count")
    pairs = []
    for i, row in enumerate(samples, -1):
        order = ["direct", "wrapper"] if i % 2 == 0 else ["wrapper", "direct"]
        require(type(row) is dict and type(row.get("pair")) is int and row["pair"] == i
                and row.get("warmup") is (i == -1) and row.get("order") == order,
                "unexpected pair order or warmup structure")
        for arm in order:
            sample = row.get(arm)
            require(type(sample) is dict and sample.get("verdict") == "MATCHED_LOGICAL_FRAMES"
                    and sample.get("oracle_sha256") == record["oracle_sha256"]
                    and integer(sample.get("wall_ns"), 1, 180 * 10**9)
                    and integer(sample.get("artifact_bytes"), 1, 16 * 1024**2),
                    "unmatched oracle or invalid process measurement")
        if i >= 0:
            pairs.append(row)
    wall_delta = [p["wrapper"]["wall_ns"] - p["direct"]["wall_ns"] for p in pairs]
    artifact_delta = [p["wrapper"]["artifact_bytes"] - p["direct"]["artifact_bytes"] for p in pairs]
    return {"source_commit": record["source_commit"], "zephyr_commit": record["zephyr_commit"],
            "report_sha256": report_sha256, "identity": ids, "oracle_sha256": record["oracle_sha256"],
            "pairs": n, "workload": WORKLOAD, "paired_wrapper_minus_direct_wall_ns_median": median(wall_delta),
            "paired_wall_ns_delta_min": min(wall_delta), "paired_wall_ns_delta_max": max(wall_delta),
            "paired_wrapper_minus_direct_artifact_bytes_median": median(artifact_delta),
            "automated_runner_only": True, "cost_input_eligible": False,
            "limits": "Direct path shares ZARC fixture and oracle; wrapper retains richer evidence."}


def evaluate(comparison):
    require(fields(comparison, {"scope", "costs"}), "invalid comparison schema")
    scope, costs = comparison["scope"], comparison["costs"]
    require(fields(scope, SCOPES) and bounded_text(scope["workload"])
            and bounded_text(scope["baseline_configuration"])
            and bounded_text(scope["candidate_configuration"])
            and integer(scope["horizon_months"], 1, 240) and integer(scope["units"], 1, 10**9)
            and pattern(scope["currency"], CURRENCY), "explicit configurations and common workload/horizon/volume/currency required")
    require(fields(costs, {"baseline", "candidate"}), "both cost ledgers required")
    missing, totals, components = [], {}, {}
    for kind in ("baseline", "candidate"):
        require(fields(costs[kind], set(CATEGORIES)), "exact cost categories required")
        fixed = variable = 0
        for cat in CATEGORIES:
            cell = costs[kind][cat]
            if cell is None:
                missing.append(f"{kind}.{cat}")
                continue
            require(fields(cell, CELLS) and cell["basis"] in ("ASSUMPTION", "MEASURED")
                    and bounded_text(cell["reference"]), "cost basis and source reference required")
            require(integer(cell["fixed_minor"], 0, MAX_MINOR)
                    and integer(cell["per_unit_minor"], 0, MAX_MINOR), "bounded integer minor units required")
            fixed += cell["fixed_minor"]
            variable += cell["per_unit_minor"]
        components[kind] = (fixed, variable)
        totals[kind] = fixed + variable * scope["units"]
    report = {"scope": scope, "missing_cost_categories": missing, "scenario_kind": "DECLARED_INPUTS_ONLY",
              "independent_comparability_verified": False, "qualification_asserted": False,
              "cost_estimates": None}
    if missing:
        report["status"] = "UNAVAILABLE_MISSING_INPUTS"
        return report
    df = components["candidate"][0] - components["baseline"][0]
    dv = components["candidate"][1] - components["baseline"][1]
    break_even = None
    if df > 0 and dv < 0:
        break_even = {"direction": "CANDIDATE_NO_MORE_EXPENSIVE_AT_OR_ABOVE",
                      "units": (df + (-dv) - 1) // (-dv)}
    elif df < 0 and dv > 0:
        break_even = {"direction": "CANDIDATE_NO_MORE_EXPENSIVE_AT_OR_BELOW",
                      "units": (-df) // dv}
    report["status"] = "SCENARIO_MODEL_ONLY"
    report["cost_estimates"] = {"total_minor_units": totals,
                                "candidate_minus_baseline_minor": totals["candidate"] - totals["baseline"],
                                "break_even": break_even}
    return report


def json_pairs(pairs):
    out = {}
    for key, value in pairs:
        require(key not in out, "duplicate JSON field")
        out[key] = value
    return out


def invalid_constant(value):
    raise ValueError("unsupported JSON constant")


def read(path):
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    require(len(raw) <= MAX_BYTES, "input exceeds byte bound")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=json_pairs,
                      parse_constant=invalid_constant), hashlib.sha256(raw).hexdigest()


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("effort", type=Path)
    cli.add_argument("comparison", type=Path)
    args = cli.parse_args(argv)
    try:
        effort, sha = read(args.effort)
        comparison, comparison_sha = read(args.comparison)
        report = {"schema": 1, "automated_workflow_evidence": summarize_effort(effort, sha),
                  "lifecycle_cost_case": evaluate(comparison), "comparison_sha256": comparison_sha}
    except (ValueError, OSError, RecursionError) as error:
        print(f"invalid lifecycle cost inputs: {error}", file=sys.stderr)
        return 2
    print(json.dumps(report, sort_keys=True, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
