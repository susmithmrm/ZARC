# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""RT-007 offline lock-path and contention record audit; not runtime proof."""
import argparse
import hashlib
from pathlib import Path
import re
import sys

from evidence_io import dumps, loads, read_bytes
from verification_categories import exact, require, text

MAX = (1 << 63) - 1


def integer(value, minimum=0):
    return type(value) is int and minimum <= value <= MAX


def audit(plan):
    exact(plan, ("schema", "commit", "configuration", "contention_ref",
                 "locks", "paths", "observations"), "lock plan")
    require(type(plan["schema"]) is int and plan["schema"] == 1, "invalid schema")
    require(isinstance(plan["commit"], str) and re.fullmatch(r"[0-9a-f]{40}", plan["commit"]),
            "invalid commit")
    require(text(plan["configuration"]) and text(plan["contention_ref"]), "missing allocation")
    require(isinstance(plan["locks"], list), "invalid locks")
    locks, ranks = {}, set()
    for row in plan["locks"]:
        exact(row, ("id", "rank", "hold_limit_us", "blocking_limit_us",
                    "priority_control", "allocation_ref"), "lock")
        require(text(row["id"]) and row["id"] not in locks, "duplicate/invalid lock")
        require(integer(row["rank"]) and row["rank"] not in ranks, "duplicate/invalid rank")
        require(integer(row["hold_limit_us"], 1) and integer(row["blocking_limit_us"]),
                "invalid lock limits")
        require(text(row["priority_control"]) and text(row["allocation_ref"]),
                "missing priority-inversion allocation")
        locks[row["id"]] = row
        ranks.add(row["rank"])
    require(isinstance(plan["paths"], list) and bool(plan["paths"]), "missing acquisition paths")
    seen, exercised, findings = set(), set(), []
    for path in plan["paths"]:
        exact(path, ("id", "source_ref", "operations"), "path")
        require(text(path["id"]) and path["id"] not in seen and text(path["source_ref"]),
                "duplicate/invalid path")
        require(isinstance(path["operations"], list), "invalid operations")
        seen.add(path["id"])
        held = []
        for op in path["operations"]:
            exact(op, ("kind", "lock"), "operation")
            kind, lock = op["kind"], op["lock"]
            require(kind in ("ACQUIRE", "RELEASE", "REMOTE_WAIT", "IO_WAIT", "LOCAL_WORK"),
                    "invalid operation")
            if kind in ("ACQUIRE", "RELEASE"):
                require(isinstance(lock, str) and lock in locks, "unknown lock")
                if kind == "ACQUIRE":
                    exercised.add(lock)
                    if lock in held or (held and locks[held[-1]]["rank"] >= locks[lock]["rank"]):
                        findings.append(path["id"] + ": acquisition order violation: " + lock)
                    held.append(lock)
                else:
                    if not held or held[-1] != lock:
                        findings.append(path["id"] + ": non-LIFO or unowned release: " + lock)
                        if lock in held:
                            held.remove(lock)
                    else:
                        held.pop()
            else:
                require(lock is None, "non-lock operation must not name a lock")
                if kind in ("REMOTE_WAIT", "IO_WAIT") and held:
                    findings.append(path["id"] + ": " + kind + " while holding shared lock")
        if held:
            findings.append(path["id"] + ": lock not released")
    require(isinstance(plan["observations"], list), "invalid observations")
    observations = {}
    for row in plan["observations"]:
        exact(row, ("lock", "samples", "max_hold_us", "max_blocking_us", "uncertainty_us",
                    "raw_ref"), "observation")
        lock = row["lock"]
        require(isinstance(lock, str) and lock in locks and lock not in observations,
                "unknown/duplicate observation lock")
        require(integer(row["samples"], 1) and all(integer(row[k]) for k in
                ("max_hold_us", "max_blocking_us", "uncertainty_us")) and text(row["raw_ref"]),
                "invalid contention observation")
        observations[lock] = row
    if not locks:
        findings.append("empty lock inventory requires reviewed no-lock rationale")
    for lock, limits in sorted(locks.items()):
        if lock not in exercised:
            findings.append(lock + ": no declared acquisition path")
        row = observations.get(lock)
        if row is None:
            findings.append(lock + ": missing contention observation")
            continue
        if row["max_hold_us"] + row["uncertainty_us"] > limits["hold_limit_us"]:
            findings.append(lock + ": hold limit exceeded including uncertainty")
        if row["max_blocking_us"] + row["uncertainty_us"] > limits["blocking_limit_us"]:
            findings.append(lock + ": blocking limit exceeded including uncertainty")
    return {"schema": 1, "requirement": "ZARC-RT-007", "commit": plan["commit"],
            "configuration": plan["configuration"], "status": "CANDIDATE_LOCK_AUDIT_NOT_ACCEPTED",
            "declared_locks": len(locks), "declared_paths": len(seen),
            "open_findings": findings, "within_declared_scope": not findings,
            "approval_asserted": False, "limitations": [
                "Declared paths are not extracted from source or proven exhaustive.",
                "Priority controls, observations and raw references are caller declarations.",
                "Actual native scheduling, contention acquisition, complete code review and approval remain open.",
            ]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        raw = read_bytes(args.plan)
        report = audit(loads(raw.decode("utf-8")))
        report["plan_sha256"] = hashlib.sha256(raw).hexdigest()
    except (OSError, ValueError, TypeError) as error:
        print("Rejected:", error, file=sys.stderr)
        return 2
    print(dumps(report, sort_keys=True, indent=2))
    return 0 if report["within_declared_scope"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
