# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Replay benign synthetic fleet rollout observations; never dispatch an update."""
import argparse
import hashlib
import json
from pathlib import Path
import re

TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}")
DIGEST = re.compile(r"[0-9a-f]{64}")
MAX_BYTES = 1024 * 1024


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def match(pattern, value):
    return type(value) is str and pattern.fullmatch(value) is not None


def fields(obj, *keys):
    return type(obj) is dict and obj.keys() == set(keys)


def unique_pairs(items):
    result = {}
    for key, value in items:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def observe(case):
    require(fields(case, "schema", "simulation", "cohort", "events") and
            type(case["schema"]) is int and case["schema"] == 1 and case["simulation"] is True,
            "synthetic input only")
    nodes, events = case["cohort"], case["events"]
    require(type(nodes) is list and 0 < len(nodes) <= 64, "cohort size")
    require(type(events) is list and len(events) <= 512, "event count")
    units = {}
    for node in nodes:
        require(fields(node, "unit", "target_sha256", "recovery_sha256"), "unit schema")
        unit, target, recovery = node["unit"], node["target_sha256"], node["recovery_sha256"]
        require(match(TOKEN, unit) and unit not in units and match(DIGEST, target) and
                match(DIGEST, recovery) and target != recovery, "cohort identity")
        units[unit] = {"unit": unit, "target_sha256": target, "recovery_sha256": recovery,
                       "state": "PLANNED", "actual_sha256": None, "last_observed_sha256": None,
                       "fixture_review_ref": None}
    paused = None
    trace = []
    for seq, event in enumerate(events, 1):
        require(fields(event, "seq", "unit", "kind", "actual_sha256", "health", "compatibility",
                       "fixture_ref"), "event schema")
        require(type(event["seq"]) is int and event["seq"] == seq, "non-contiguous event sequence")
        unit, kind, actual = event["unit"], event["kind"], event["actual_sha256"]
        health, compatibility, ref = event["health"], event["compatibility"], event["fixture_ref"]
        require(match(TOKEN, unit) and unit in units, "event unit identity")
        require(kind in ("STAGE", "INSTALL_OBSERVED", "HEALTH_REVIEW", "UNAVAILABLE", "RECOVERY_OBSERVED"),
                "event kind")
        if kind in ("STAGE", "UNAVAILABLE"):
            require(all(v is None for v in (actual, health, compatibility, ref)), "event payload")
        elif kind == "INSTALL_OBSERVED":
            require(match(DIGEST, actual) and all(v is None for v in (health, compatibility, ref)),
                    "installed identity without health or review")
        else:
            require(match(DIGEST, actual) and health in ("OK", "FAILED") and
                    compatibility in ("COMPATIBLE", "INCOMPATIBLE") and match(TOKEN, ref),
                    "fixture outcome fields")

        node, decision = units[unit], "RECORDED"
        before = node["state"]
        if kind == "STAGE":
            require(before == "PLANNED", "stage transition")
            if paused:
                decision = "STAGE_BLOCKED_BY_PAUSE"
            else:
                node["state"] = "STAGED"
        elif kind == "INSTALL_OBSERVED":
            require(before == "STAGED", "install observation transition")
            # A post-pause observation can report an already in-flight installation;
            # it must not be suppressed or treated as a fresh staging decision.
            node["state"] = "INSTALLED_UNACCEPTED" if actual == node["target_sha256"] else "FAILED"
            node.update(actual_sha256=actual, last_observed_sha256=actual)
            if actual != node["target_sha256"] and not paused:
                paused = {"seq": seq, "unit": unit, "reason": "UNEXPECTED_INSTALLED_IDENTITY"}
        elif kind == "HEALTH_REVIEW":
            require(before == "INSTALLED_UNACCEPTED" and actual == node["actual_sha256"], "health identity or transition")
            ok = health == "OK" and compatibility == "COMPATIBLE"
            node.update(state="FIXTURE_ACCEPTED" if ok else "FAILED", fixture_review_ref=ref)
            if not ok and not paused:
                paused = {"seq": seq, "unit": unit, "reason": "FAILED_HEALTH_OR_COMPATIBILITY"}
        elif kind == "UNAVAILABLE":
            require(before != "UNAVAILABLE", "duplicate unavailable transition")
            node.update(state="UNAVAILABLE", actual_sha256=None, fixture_review_ref=None)
            if not paused:
                paused = {"seq": seq, "unit": unit, "reason": "UNIT_UNAVAILABLE"}
        else:
            require(before in ("FAILED", "UNAVAILABLE"), "recovery transition")
            require(actual == node["recovery_sha256"] and health == "OK" and
                    compatibility == "COMPATIBLE", "recovery fixture criteria")
            node.update(state="RECOVERED", actual_sha256=actual, last_observed_sha256=actual,
                        fixture_review_ref=ref)
        trace.append({"seq": seq, "unit": unit, "kind": kind, "before": before,
                      "after": node["state"], "actual_sha256": node["actual_sha256"],
                      "health": health, "compatibility": compatibility, "fixture_ref": ref,
                      "decision": decision})
    return {"schema": 1, "scope": "SYNTHETIC_OFFLINE_ONLY", "pause": paused, "trace": trace,
            "units": [units[unit] for unit in sorted(units)], "dispatched_operations": 0,
            "authority_verified": False, "formal_acceptance": "OPEN"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    args = parser.parse_args()
    try:
        with args.fixture.open("rb") as f:
            data = f.read(MAX_BYTES + 1)
        require(0 < len(data) <= MAX_BYTES, "fixture size")
        result = observe(json.loads(data.decode("utf-8"), object_pairs_hook=unique_pairs))
    except (OSError, ValueError) as err:
        parser.exit(2, f"fixture refused: {err}\n")
    result["fixture_sha256"] = hashlib.sha256(data).hexdigest()
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
