# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Reconcile bounded Zephyr fixture thread snapshots; no admission verdict."""
import argparse
import json
import re
from pathlib import Path

PHASES = ("before", "active", "after")
ROW = re.compile(r"ZARC_CTX_ROW (before|active|after) ([MWU]) (-?\d+) ([\w.\-]{1,23})", re.ASCII)
TOTAL = re.compile(r"ZARC_CTX_TOTAL (before|active|after) (\d+)", re.ASCII)
STACK = re.compile(r"ZARC_CTX_STACK worker (\d+)", re.ASCII)


def reconcile(log):
    snapshots = {phase: [] for phase in PHASES}
    totals = {}
    stack = None
    for line in log.splitlines():
        if not line.startswith("ZARC_CTX_"):
            continue
        row, total, worker_stack = ROW.fullmatch(line), TOTAL.fullmatch(line), STACK.fullmatch(line)
        if row:
            phase, role, priority, name = row.groups()
            if phase in totals or len(snapshots[phase]) == 24:
                raise ValueError(f"{phase}: late row or capacity exceeded")
            snapshots[phase].append({"role": role, "priority": int(priority), "name": name})
        elif total:
            phase, count = total.groups()
            if phase in totals:
                raise ValueError(f"{phase}: duplicate total")
            totals[phase] = int(count)
        elif worker_stack and stack is None:
            stack = int(worker_stack.group(1))
        else:
            raise ValueError(f"malformed or duplicate inventory line: {line}")
    if stack is None or stack < 2048:
        raise ValueError("missing or too-small declared fixture worker stack")
    for phase, rows in snapshots.items():
        if totals.get(phase) != len(rows):
            raise ValueError(f"{phase}: unresolved snapshot count")
        monitor = [r for r in rows if r["role"] == "M"]
        worker = [r for r in rows if r["role"] == "W"]
        if len(monitor) != 1 or monitor[0]["name"] != "zarc_monitor":
            raise ValueError(f"{phase}: fixture monitor identity mismatch")
        expected = [{"role": "W", "priority": 5, "name": "zarc_worker"}] if phase == "active" else []
        if worker != expected:
            raise ValueError(f"{phase}: fixture worker identity or priority mismatch")
    return {
        "scope": "Zephyr kernel thread list in a native fixture; not runnable-context admission",
        "fixture_worker": {
            "owner": "reference fixture", "trigger": "explicit k_thread_start",
            "expected_priority": 5, "declared_stack_bytes": stack,
            "deadline": "UNALLOCATED", "blocking_budget": "UNALLOCATED",
        },
        "snapshots": snapshots,
        "unreconciled_rows": {
            phase: [r for r in rows if r["role"] == "U"] for phase, rows in snapshots.items()
        },
        "not_examined": ["interrupts", "callbacks", "unobserved lifetimes", "physical vendor contexts"],
        "approval": "OPEN",
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("log", type=Path)
    args = cli.parse_args()
    print(json.dumps(reconcile(args.log.read_text(encoding="utf-8")), indent=2))
