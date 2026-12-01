# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Candidate lifecycle comparison for VER-017 and ADOPT-042; not market evidence."""
import argparse
import hashlib
from pathlib import Path
import re
import sys

from evidence_io import dumps, loads, read_bytes
from verification_categories import exact, require, text

COSTS = ("licenses", "loaded_engineering", "hardware_bom", "integration",
         "validation_qualification", "migration", "manufacturing",
         "maintenance_support", "field_costs")
SCOPE = ("functionality", "workload", "operating_conditions", "assurance_scope",
         "horizon_months", "volume", "currency", "price_basis")
MAX = (1 << 63) - 1


def amount(value, minimum=0):
    return type(value) is int and minimum <= value <= MAX


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def validate_scope(scope):
    exact(scope, SCOPE, "comparison scope")
    for key in ("functionality", "workload", "operating_conditions",
                "assurance_scope", "price_basis"):
        require(text(scope[key]), "missing scope " + key)
    require(amount(scope["horizon_months"], 1) and amount(scope["volume"], 1),
            "invalid horizon/volume")
    require(isinstance(scope["currency"], str) and re.fullmatch(r"[A-Z]{3}", scope["currency"]),
            "invalid currency code")


def validate_quantity(record, label):
    exact(record, ("value", "lower", "upper", "source", "assumption"), label)
    require(text(record["source"]) and text(record["assumption"]), label + ": missing provenance")
    if record["value"] is None:
        require(record["lower"] is None and record["upper"] is None,
                label + ": unavailable quantity cannot carry bounds")
    else:
        require(all(amount(record[k]) for k in ("value", "lower", "upper"))
                and record["lower"] <= record["value"] <= record["upper"],
                label + ": invalid quantity or sensitivity interval")


def validate_side(side, label):
    exact(side, ("architecture", "configuration", "revision", "scope", "input_ref",
                 "status", "findings", "effort_minutes", "cost_minor_units"), label)
    for name in ("architecture", "configuration", "input_ref"):
        require(text(side[name]), label + ": missing " + name)
    require(isinstance(side["revision"], str) and re.fullmatch(r"[0-9a-f]{40}", side["revision"]),
            label + ": invalid revision")
    validate_scope(side["scope"])
    require(side["status"] in ("RECORDED", "FAILED", "UNAVAILABLE"), label + ": invalid status")
    require(isinstance(side["findings"], list) and all(text(x) for x in side["findings"]),
            label + ": invalid findings")
    require(side["status"] == "RECORDED" or bool(side["findings"]), label + ": missing failure reason")
    validate_quantity(side["effort_minutes"], label + " effort")
    exact(side["cost_minor_units"], COSTS, label + " costs")
    for name, value in side["cost_minor_units"].items():
        validate_quantity(value, label + " " + name)
    if side["status"] == "UNAVAILABLE":
        require(side["effort_minutes"]["value"] is None and
                all(x["value"] is None for x in side["cost_minor_units"].values()),
                label + ": unavailable result has quantities")


def aggregate(costs):
    if any(v["value"] is None for v in costs.values()):
        return None
    return {key: sum(v[key] for v in costs.values()) for key in ("value", "lower", "upper")}


def compare(candidate, baseline, target):
    if candidate is None or baseline is None or candidate["value"] is None or baseline["value"] is None:
        return {"status": "UNAVAILABLE", "target_basis_points": target}
    if baseline["value"] == 0:
        return {"status": "ZERO_BASELINE", "target_basis_points": target,
                "candidate": candidate["value"], "baseline": 0}
    b, c = baseline["value"], candidate["value"]
    result = {"status": "DECLARED_INPUTS_ONLY", "target_basis_points": target,
              "candidate": c, "baseline": b,
              "savings_basis_points_floor": (b - c) * 10000 // b,
              "target_met_on_declared_inputs": (b - c) * 10000 >= target * b,
              "sensitivity_basis_points_floor": None}
    # Independent interval endpoints give a conservative rectangular range.
    # This is not a statistical confidence interval or a correlated scenario.
    if baseline["lower"] > 0:
        low = (baseline["lower"] - candidate["upper"]) * 10000 // baseline["lower"]
        high = (baseline["upper"] - candidate["lower"]) * 10000 // baseline["upper"]
        result["sensitivity_basis_points_floor"] = [low, high]
        result["target_met_at_worst_declared_bounds"] = (
            (baseline["lower"] - candidate["upper"]) * 10000 >= target * baseline["lower"])
    return result


def audit(protocol, candidate, baseline):
    exact(protocol, ("schema", "kind", "protocol_ref", "baseline_access_ref",
                     "scope", "cost_accounting_ref"), "protocol")
    require(type(protocol["schema"]) is int and protocol["schema"] == 1, "invalid schema")
    require(protocol["kind"] == "LIFECYCLE_SYSTEM", "unsupported comparison kind")
    for key in ("protocol_ref", "baseline_access_ref", "cost_accounting_ref"):
        require(text(protocol[key]), "missing " + key)
    validate_scope(protocol["scope"])
    validate_side(candidate, "candidate")
    validate_side(baseline, "baseline")
    findings = []
    for label, side in (("candidate", candidate), ("baseline", baseline)):
        for field in SCOPE:
            if side["scope"][field] != protocol["scope"][field]:
                findings.append(label + ": scope mismatch: " + field)
        if side["status"] != "RECORDED":
            findings.append(label + ": " + side["status"])
        for item in side["findings"]:
            findings.append(label + ": " + item)
        if side["effort_minutes"]["value"] is None:
            findings.append(label + ": effort unavailable")
        for name in COSTS:
            if side["cost_minor_units"][name]["value"] is None:
                findings.append(label + ": cost unavailable: " + name)
    comparable = all(side["scope"] == protocol["scope"] and side["status"] == "RECORDED"
                     for side in (candidate, baseline))
    effort = compare(candidate["effort_minutes"], baseline["effort_minutes"], 3000)
    cost = compare(aggregate(candidate["cost_minor_units"]), aggregate(baseline["cost_minor_units"]), 2500)
    if not comparable:
        effort = {"status": "NOT_COMPARABLE", "target_basis_points": 3000}
        cost = {"status": "NOT_COMPARABLE", "target_basis_points": 2500}
    for label, result in (("effort", effort), ("cost", cost)):
        if result["status"] == "ZERO_BASELINE":
            findings.append(label + ": zero baseline prevents relative comparison")
    return {"schema": 1, "requirements": ["ZARC-VER-017", "ZARC-ADOPT-042"],
            "status": "CANDIDATE_COMPARISON_NOT_ACCEPTED", "protocol": protocol,
            "candidate": candidate, "baseline": baseline, "declared_scope_matches": comparable,
            "effort": effort, "lifecycle_cost": cost, "open_findings": findings,
            "approval_asserted": False, "limitations": [
                "Scope equivalence, lawful access, protocol timing and source authenticity require independent review.",
                "Costs are total minor currency units over the declared horizon and volume; no currency conversion.",
                "The cost-accounting reference must establish nonoverlap and justify zero entries; this tool cannot verify it.",
                "Uncertainty intervals are caller-supplied sensitivity bounds, not statistical confidence intervals.",
                "No economic superiority, achieved savings, independent measurement or product acceptance is asserted.",
            ]}


def audit_files(protocol, candidate, baseline):
    raw = [read_bytes(path) for path in (protocol, candidate, baseline)]
    report = audit(*(loads(item.decode("utf-8")) for item in raw))
    report["input_sha256"] = dict(zip(("protocol", "candidate", "baseline"), map(digest, raw)))
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("protocol", "candidate", "baseline"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        report = audit_files(args.protocol, args.candidate, args.baseline)
    except (OSError, ValueError, TypeError) as error:
        print("Rejected:", error, file=sys.stderr)
        return 2
    print(dumps(report, sort_keys=True, indent=2))
    return 1 if report["open_findings"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
