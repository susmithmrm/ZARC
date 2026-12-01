# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""RT-012 candidate arithmetic; never establish physical acceptance."""
import argparse
import hashlib
from pathlib import Path
import re
import sys

from evidence_io import dumps, loads, read_bytes

PLAN_FIELDS = {
    "schema", "profile", "configuration", "target", "firmware_sha256",
    "linker_map_sha256", "runtime_high_water_sha256", "accounting_assumptions",
    "flash", "ram",
}
FLASH_FIELDS = {"budget_bytes", "linked_image_bytes", "additional_reserved_bytes"}
RAM_FIELDS = {
    "budget_bytes", "static_excluding_stack_pool_bytes", "additional_reserved_bytes",
    "allocated_stack_bytes", "allocated_pool_bytes",
    "observed_stack_high_water_bytes", "observed_pool_high_water_bytes",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    require(isinstance(raw, bytes) and bool(raw), "missing artifact snapshot")
    return hashlib.sha256(raw).hexdigest()


def fields(record, expected, label):
    require(isinstance(record, dict) and set(record) == expected, label + ": exact fields required")


def amounts(record, expected, label):
    fields(record, expected, label)
    for name, value in record.items():
        minimum = 1 if name == "budget_bytes" else 0
        require(type(value) is int and minimum <= value <= (1 << 64) - 1,
                label + ": invalid byte count: " + name)


def headroom(budget, used):
    remaining = budget - used
    # Compare exact integers; never round 19.999% up to an acceptable result.
    return {"budget_bytes": budget, "used_bytes": used, "remaining_bytes": remaining,
            "headroom_permille_floor": remaining * 1000 // budget,
            "at_least_20_percent": 5 * remaining >= budget}


def evaluate(plan, firmware, linker_map, high_water):
    fields(plan, PLAN_FIELDS, "plan")
    require(type(plan["schema"]) is int and plan["schema"] == 1, "unsupported plan schema")
    require(plan["profile"] == "G1-C-LAB", "RT-012 applies only to G1-C-LAB")
    for key in ("configuration", "target"):
        value = plan[key]
        require(isinstance(value, str) and bool(value.strip()) and len(value) <= 256,
                "missing " + key)
    for key, raw in (("firmware_sha256", firmware), ("linker_map_sha256", linker_map),
                     ("runtime_high_water_sha256", high_water)):
        value = plan[key]
        require(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None
                and value == digest(raw), "artifact identity mismatch: " + key)
    assumptions = plan["accounting_assumptions"]
    require(isinstance(assumptions, list) and 0 < len(assumptions) <= 64
            and all(isinstance(item, str) and item.strip() and len(item) <= 1024
                    for item in assumptions), "explicit accounting assumptions required")
    flash, ram = plan["flash"], plan["ram"]
    amounts(flash, FLASH_FIELDS, "flash")
    amounts(ram, RAM_FIELDS, "ram")
    f = headroom(flash["budget_bytes"], flash["linked_image_bytes"] + flash["additional_reserved_bytes"])
    rr = headroom(ram["budget_bytes"], ram["static_excluding_stack_pool_bytes"]
                  + ram["additional_reserved_bytes"] + ram["allocated_stack_bytes"]
                  + ram["allocated_pool_bytes"])
    high_water_within = (ram["observed_stack_high_water_bytes"] <= ram["allocated_stack_bytes"]
                         and ram["observed_pool_high_water_bytes"] <= ram["allocated_pool_bytes"])
    return {
        "schema": 1, "requirement": "ZARC-RT-012", "status": "RECORDED_NOT_ACCEPTED",
        "profile": plan["profile"], "configuration": plan["configuration"], "target": plan["target"],
        "firmware_sha256": plan["firmware_sha256"], "linker_map_sha256": plan["linker_map_sha256"],
        "runtime_high_water_sha256": plan["runtime_high_water_sha256"],
        "flash": f, "ram": rr, "flash_accounting": flash, "ram_accounting": ram,
        "observed_high_water_within_allocations": high_water_within,
        "within_declared_allocations": (f["at_least_20_percent"] and rr["at_least_20_percent"]
                                        and high_water_within),
        "accounting_assumptions": assumptions, "approval_asserted": False,
        "limitations": [
            "Caller supplies disjoint accounting categories; linked/static values must exclude separately counted reservations, stacks and pools.",
            "Raw artifact hashes bind the supplied snapshots; the tool does not derive byte counts from those artifacts or authenticate acquisition.",
            "Actual approved physical target, reserved regions, maximum allocated stacks/pools, independently measured high-water and accountable review remain required.",
        ],
    }



def uint(value, minimum=0, maximum=(1 << 64) - 1):
    return type(value) is int and minimum <= value <= maximum


ADVISORY_RESOURCES = {"ram_bytes", "storage_bytes", "execution_ticks", "energy_units"}


def evaluate_advisory_budget(plan):
    """Synthetic declared budget arithmetic; does not measure a target."""
    fields(plan, {"schema", "status", "target", "owner", "authority", "fallback",
                  "queue_slots", "active_slots", "max_job_ticks", "limits",
                  "local_reserved", "advisory_fixed", "per_job"}, "advisory plan")
    require(type(plan["schema"]) is int and plan["schema"] == 1
            and plan["status"] == "CANDIDATE_NOT_ADMITTED", "invalid advisory plan identity")
    require(all(isinstance(plan[k], str) and 0 < len(plan[k].strip()) <= 128
                for k in ("target", "owner")), "missing target or owner")
    require(plan["authority"] == "ADVISORY_ONLY" and plan["fallback"] == "UNAVAILABLE_NO_EFFECT",
            "advisory scope cannot grant control authority")
    require(uint(plan["queue_slots"], 0, 16) and uint(plan["active_slots"], 1, 16)
            and uint(plan["max_job_ticks"], 1), "invalid job allocation")
    for group in ("limits", "local_reserved", "advisory_fixed", "per_job"):
        fields(plan[group], ADVISORY_RESOURCES, group)
        require(all(uint(v, 1 if group == "limits" else 0)
                    for v in plan[group].values()), "invalid resource quantity")
    require(0 < plan["per_job"]["execution_ticks"] <= plan["max_job_ticks"],
            "per-job execution allocation exceeds deadline")
    # Conservative: reserve all four categories for every outstanding job,
    # including queued jobs; no overlap or reuse credit is inferred.
    slots = plan["queue_slots"] + plan["active_slots"]
    totals = {k: plan["local_reserved"][k] + plan["advisory_fixed"][k] +
              slots * plan["per_job"][k] for k in sorted(ADVISORY_RESOURCES)}
    remaining = {k: plan["limits"][k] - totals[k] for k in totals}
    return {"status": "DECLARED_BUDGET_CHECKED_NOT_ACCEPTED",
            "target": plan["target"], "total_reserved": totals, "remaining": remaining,
            "within_declared_allocations": all(v >= 0 for v in remaining.values()),
            "authority_granted": False, "measurement_asserted": False, "approval_asserted": False}


def replay_advisory_jobs(plan, events):
    """Bounded synthetic queue replay. No provider, scheduler or job execution."""
    budget = evaluate_advisory_budget(plan)
    require(budget["within_declared_allocations"], "declared resource budget exceeded")
    require(isinstance(events, list) and len(events) <= 128, "invalid replay size")
    epoch, last_tick, last_token = 1, 0, 0
    available = False
    jobs, outcomes = {}, []
    peak = 0

    def outcome(tick, token, state, job_epoch=None):
        outcomes.append({"tick": tick, "epoch": epoch if job_epoch is None else job_epoch,
                         "token": token, "outcome": state})

    for event in events:
        fields(event, {"kind", "tick", "epoch", "token", "deadline"}, "replay event")
        kind, now, supplied_epoch = event["kind"], event["tick"], event["epoch"]
        token, deadline = event["token"], event["deadline"]
        require(kind in ("AVAILABLE", "UNAVAILABLE", "SUBMIT", "START", "COMPLETE", "TICK", "RESET")
                and uint(now, last_tick) and uint(supplied_epoch, 1), "invalid event or time order")
        if kind == "RESET":
            require(supplied_epoch > epoch and token is None and deadline is None,
                    "reset must establish a newer epoch")
        else:
            require(supplied_epoch == epoch, "stale or foreign provider epoch")
        if kind in ("SUBMIT", "START", "COMPLETE"):
            require(uint(token, 1), "missing job token")
        else:
            require(token is None, "unexpected job token")
        require((kind == "SUBMIT" and uint(deadline, now) and
                 0 < deadline - now <= plan["max_job_ticks"]) or
                (kind != "SUBMIT" and deadline is None), "invalid job deadline")

        last_tick = now
        for expired in sorted(t for t, j in jobs.items() if now >= j["deadline"]):
            del jobs[expired]
            outcome(now, expired, "TIMEOUT")
        if kind == "RESET":
            for t in sorted(jobs):
                outcome(now, t, "RESET_UNAVAILABLE")
            jobs.clear()
            epoch, last_token, available = supplied_epoch, 0, False
        elif kind == "AVAILABLE":
            available = True
        elif kind == "UNAVAILABLE":
            available = False
            for t in sorted(jobs):
                outcome(now, t, "PROVIDER_UNAVAILABLE")
            jobs.clear()
        elif kind == "SUBMIT":
            require(token > last_token, "non-increasing job token")
            last_token = token
            queued = sum(j["state"] == "QUEUED" for j in jobs.values())
            running = sum(j["state"] == "RUNNING" for j in jobs.values())
            if not available:
                outcome(now, token, "PROVIDER_UNAVAILABLE")
            elif running < plan["active_slots"] and queued == 0:
                jobs[token] = {"state": "RUNNING", "deadline": deadline}
                outcome(now, token, "CANDIDATE_RUNNING")
            elif queued < plan["queue_slots"]:
                jobs[token] = {"state": "QUEUED", "deadline": deadline}
                outcome(now, token, "CANDIDATE_QUEUED")
            else:
                outcome(now, token, "CAPACITY")
        elif kind == "START":
            running = sum(j["state"] == "RUNNING" for j in jobs.values())
            if (not available or token not in jobs or jobs[token]["state"] != "QUEUED"
                    or running >= plan["active_slots"]):
                outcome(now, token, "START_REJECTED")
            elif token != min(t for t, j in jobs.items() if j["state"] == "QUEUED"):
                outcome(now, token, "START_REJECTED")
            else:
                jobs[token]["state"] = "RUNNING"
                outcome(now, token, "CANDIDATE_RUNNING")
        elif kind == "COMPLETE":
            if not available or token not in jobs or jobs[token]["state"] != "RUNNING":
                outcome(now, token, "COMPLETION_REJECTED")
            else:
                del jobs[token]
                outcome(now, token, "DECLARED_ADVISORY_COMPLETION")
        peak = max(peak, len(jobs))
    return {"status": "SYNTHETIC_REPLAY_NOT_ACCEPTED", "outcomes": outcomes,
            "pending": [{"token": t, **jobs[t]} for t in sorted(jobs)],
            "epoch": epoch, "peak_outstanding": peak, "authority_granted": False,
            "provider_execution_asserted": False, "approval_asserted": False}


def evaluate_distribution_fixture(policy, samples):
    """Fixed-window synthetic category counts; never infer or modify a model."""
    fields(policy, {"window_size", "reference_permille", "deviation_permille",
                    "max_window_ticks", "max_summaries"}, "monitor policy")
    require(uint(policy["window_size"], 2, 64) and
            uint(policy["reference_permille"], 0, 1000) and
            uint(policy["deviation_permille"], 1, 1000) and
            uint(policy["max_window_ticks"], 1) and uint(policy["max_summaries"], 1, 16),
            "invalid monitoring allocation")
    require(isinstance(samples, list) and len(samples) <= 1024, "invalid monitoring replay size")
    count, high, last_sequence, last_tick = 0, 0, 0, 0
    first_tick = 0
    summaries, discarded = [], 0
    size = policy["window_size"]
    for row in samples:
        fields(row, {"sequence", "tick", "category"}, "monitor sample")
        seq, tick, category = row["sequence"], row["tick"], row["category"]
        require(uint(seq, last_sequence + 1) and uint(tick, last_tick)
                and uint(category, 0, 1), "invalid category or ordering")
        if count and seq != last_sequence + 1:
            count, high = 0, 0
            discarded += 1
        if not count:
            first_tick = tick
        count += 1
        high += category
        last_sequence, last_tick = seq, tick
        if count == size:
            elapsed = tick - first_tick
            # Exact integer comparison avoids rounding a threshold crossing.
            deviation = abs(high * 1000 - policy["reference_permille"] * size)
            status = ("WINDOW_LATE" if elapsed > policy["max_window_ticks"] else
                      "DEVIATION" if deviation >= policy["deviation_permille"] * size else "WITHIN")
            summaries.append({"last_sequence": seq, "high_count": high, "sample_count": size,
                              "elapsed_ticks": elapsed, "status": status})
            if len(summaries) > policy["max_summaries"]:
                summaries.pop(0)
            count, high = 0, 0
    return {"status": "SYNTHETIC_MONITOR_NOT_ACCEPTED", "summaries": summaries,
            "partial_count": count, "discarded_incomplete_windows": discarded,
            "model_change_authorized": False, "approval_asserted": False,
            "actual_detection_latency_measured": False}

def evaluate_files(plan_path, firmware_path, map_path, high_water_path):
    raw = read_bytes(plan_path)
    result = evaluate(loads(raw.decode("utf-8")), read_bytes(firmware_path),
                      read_bytes(map_path), read_bytes(high_water_path))
    result["plan_sha256"] = digest(raw)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--firmware", type=Path, required=True)
    parser.add_argument("--linker-map", type=Path, required=True)
    parser.add_argument("--high-water", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        result = evaluate_files(args.plan, args.firmware, args.linker_map, args.high_water)
    except (OSError, ValueError, TypeError) as error:
        print("Rejected:", error, file=sys.stderr)
        return 2
    print(dumps(result, indent=2, sort_keys=True))
    return 0 if result["within_declared_allocations"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
