"""Offline comparison of supplied benign virtual-indicator simulation traces.

Not a simulator, FMI adapter, hardware controller, or acceptance gate.
"""
import argparse
from pathlib import Path
import re
import sys

from evidence_io import dumps, loads, read_bytes
from resource_headroom import digest, fields, require, uint

PROFILE = "ZARC_BENIGN_SIM_TRACE_V1"
MAX_SAMPLES = 4096


def label(value):
    return isinstance(value, str) and 0 < len(value.strip()) <= 1024


def signed(value):
    return type(value) is int and -(1 << 31) <= value < (1 << 31)


def sha(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def audit(plan, scenario_raw, native_raw, peer_raw):
    fields(plan, {"schema", "status", "profile", "scenario_sha256", "native_sha256",
                  "peer_sha256", "native_provider", "peer_provider", "configuration",
                  "timebase", "step_ticks", "seed", "unit", "tolerance", "limitations"},
           "simulation plan")
    require(type(plan["schema"]) is int and plan["schema"] == 1
            and plan["status"] == "CANDIDATE_NOT_ACCEPTED" and plan["profile"] == PROFILE,
            "unsupported comparison scope")
    require(all(label(plan[k]) for k in ("native_provider", "peer_provider", "configuration",
                "timebase", "unit")), "missing comparison identity")
    require(plan["native_provider"] != plan["peer_provider"], "distinct declared providers required")
    require(uint(plan["step_ticks"], 1) and uint(plan["seed"])
            and uint(plan["tolerance"], 0, (1 << 32) - 1), "invalid time/seed/tolerance")
    require(isinstance(plan["limitations"], list) and 0 < len(plan["limitations"]) <= 64
            and all(label(x) for x in plan["limitations"]), "missing model limitations")
    for key, raw in (("scenario_sha256", scenario_raw), ("native_sha256", native_raw),
                     ("peer_sha256", peer_raw)):
        require(isinstance(raw, bytes) and 0 < len(raw) <= 2 * 1024 * 1024
                and sha(plan[key]) and digest(raw) == plan[key], "input digest/size mismatch: " + key)
    scenario = loads(scenario_raw.decode("utf-8"))
    fields(scenario, {"schema", "profile", "seed", "timebase", "step_ticks", "inputs"}, "scenario")
    require(type(scenario["schema"]) is int and scenario["schema"] == 1
            and scenario["profile"] == PROFILE and uint(scenario["seed"])
            and uint(scenario["step_ticks"], 1)
            and all(scenario[k] == plan[k] for k in ("seed", "timebase", "step_ticks")),
            "scenario identity mismatch")
    inputs = scenario["inputs"]
    require(isinstance(inputs, list) and 0 < len(inputs) <= MAX_SAMPLES
            and (len(inputs) - 1) * plan["step_ticks"] < (1 << 64), "invalid sample count")
    for index, row in enumerate(inputs):
        fields(row, {"tick", "indicator_request"}, "scenario input")
        require(uint(row["tick"]) and row["tick"] == index * plan["step_ticks"]
                and type(row["indicator_request"]) is int and row["indicator_request"] in (0, 1),
                "invalid scenario tick or benign input")

    def read_trace(raw, provider):
        trace = loads(raw.decode("utf-8"))
        fields(trace, {"schema", "profile", "provider", "configuration", "scenario_sha256",
                       "unit", "timebase", "outputs"}, "trace")
        require(type(trace["schema"]) is int and trace["schema"] == 1
                and trace["profile"] == PROFILE and trace["provider"] == provider
                and all(trace[k] == plan[k] for k in ("configuration", "scenario_sha256",
                                                     "unit", "timebase")), "trace identity mismatch")
        rows = trace["outputs"]
        require(isinstance(rows, list) and len(rows) == len(inputs), "incomplete trace")
        for index, row in enumerate(rows):
            fields(row, {"tick", "state", "value"}, "simulation output")
            require(uint(row["tick"]) and row["tick"] == inputs[index]["tick"], "trace tick mismatch")
            require(row["state"] in ("VALID", "UNAVAILABLE")
                    and ((row["state"] == "VALID" and signed(row["value"]))
                         or (row["state"] == "UNAVAILABLE" and row["value"] is None)),
                    "invalid output validity/value")
        return rows

    native = read_trace(native_raw, plan["native_provider"])
    peer = read_trace(peer_raw, plan["peer_provider"])
    findings, comparisons, differences = [], [], []
    for a, b in zip(native, peer):
        difference = None
        if a["state"] != b["state"]:
            findings.append({"tick": a["tick"], "reason": "VALIDITY_MISMATCH"})
        elif a["state"] == "VALID":
            difference = abs(a["value"] - b["value"])
            differences.append(difference)
            if difference > plan["tolerance"]:
                findings.append({"tick": a["tick"], "reason": "TOLERANCE_EXCEEDED"})
        comparisons.append({"tick": a["tick"], "native": a, "peer": b, "absolute_difference": difference})
    if not differences:
        findings.append({"tick": None, "reason": "NO_COMPARABLE_VALID_OUTPUTS"})
    return {"schema": 1, "status": "SIMULATION_COMPARISON_NOT_ACCEPTED",
            "profile": PROFILE, "configuration": plan["configuration"],
            "scenario_sha256": plan["scenario_sha256"], "native_sha256": plan["native_sha256"],
            "peer_sha256": plan["peer_sha256"], "seed": plan["seed"],
            "timebase": plan["timebase"], "step_ticks": plan["step_ticks"],
            "unit": plan["unit"], "tolerance": plan["tolerance"], "limitations": plan["limitations"],
            "comparisons": comparisons, "findings": findings,
            "max_absolute_difference": max(differences) if differences else None,
            "within_declared_tolerance": not findings, "execution_asserted": False,
            "independent_provider_verified": False, "fmi_conformance_asserted": False,
            "physical_validation_asserted": False, "approval_asserted": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("plan", "scenario", "native", "peer"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        raw = read_bytes(args.plan)
        report = audit(loads(raw.decode("utf-8")), read_bytes(args.scenario),
                       read_bytes(args.native), read_bytes(args.peer))
        report["plan_sha256"] = digest(raw)
    except (OSError, ValueError, TypeError) as error:
        print("Rejected:", error, file=sys.stderr)
        return 2
    print(dumps(report, sort_keys=True, indent=2))
    return 0 if report["within_declared_tolerance"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
