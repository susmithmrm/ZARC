# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Companion architecture timing alternative sensitivity, not target admission."""
import argparse
import copy
import subprocess
from pathlib import Path

from evidence_io import atomic_write, dumps, load, loads
from timing_analysis import analyze
from swe2_native_evidence import committed_source
from wp01_graph import canonical

ROOT = Path(__file__).resolve().parents[1]
SCENARIOS_US = (0, 1000, 2000, 3000, 3500, 4000, 6400, 6500, 7000)


def evaluate(manifest, link_report):
    if manifest["profile"] != "companion" or link_report["status"] != "NATIVE_LINK_STORAGE_EVIDENCE_NOT_ADMITTED":
        raise ValueError("wrong companion analysis scope")
    original = {t["name"]: t for t in manifest["tasks"]}
    owner = copy.deepcopy(original["controller_owner"])
    worker = copy.deepcopy(original["virtual_device"])
    period = owner["period_us"]
    deadline = owner["deadline_us"]
    # Actual fixture has a sample exchange plus a same-iteration effect
    # exchange in the smoke path. The 4 ms per-call timeout is not a measured
    # maximum, and timer quantization/dispatch delay may extend suspension.
    sync_timeout_allowance = 2 * owner["blocking_us"]
    # The hypothetical alternative uses the *declared* execution/jitter costs,
    # an asynchronous handoff, and a sporadic worker with enforced 8 ms
    # minimum interarrival, no catch-up burst or provider self-suspension.
    # None of these are approved or established upper bounds.
    owner["blocking_us"] = 0
    worker["period_us"] = deadline
    worker["deadline_us"] = deadline
    worker["blocking_us"] = 0
    rows = []
    for interference in SCENARIOS_US:
        tasks = [copy.deepcopy(owner), copy.deepcopy(worker)]
        if interference:
            tasks.append({"name": "hypothetical_interference", "priority": 0,
                          "period_us": period, "deadline_us": period,
                          "execution_us": interference, "blocking_us": 0, "jitter_us": 0})
        result = analyze(tasks, uniprocessor=True, fully_preemptive=True, no_self_suspension=True)
        # Conservative serial envelope for one owner submission + provider
        # completion. It double-counts interference that could be shared;
        # failure of this sufficient test is not proof of infeasibility.
        joint = result[owner["name"]]["response_us"] + result[worker["name"]]["response_us"]
        rows.append({"synthetic_interference_execution_us": interference,
                     "response_analysis": result,
                     "joint_owner_worker_envelope_us": joint,
                     "conditional_individual_deadlines": all(x["admitted"] for x in result.values()),
                     "conditional_completion_before_next_nominal_release":
                         all(x["admitted"] for x in result.values()) and
                         joint <= period - owner["jitter_us"]})
    companion = [row for row in link_report["profiles"] if row["profile"] == "companion"]
    if len(companion) != 1:
        raise ValueError("companion ELF inventory unavailable")
    queue_rows = []
    for q in companion[0]["queues"]:
        storage = q["storage"]
        if storage is None:
            raise ValueError("unresolved static queue storage")
        queue_rows.append({"name": q["queue"], "source_slots": storage["source_declared_slots"],
                           "backing_bytes": storage["storage_bytes"],
                           "object_bytes": sum(x["bytes"] for x in q["objects"]),
                           "occupancy": "NOT_MEASURED",
                           "class_allocation": "OPEN"})
    return {"status": "CONDITIONAL_ALTERNATIVE_ANALYSIS_NOT_ADMITTED",
            "source_commit": link_report["evidence_commit"],
            "retained_synchronous": {
                "timeout_allowance_us": sync_timeout_allowance,
                "candidate_deadline_us": deadline,
                "remaining_nominal_deadline_after_timeout_allowance_us": deadline - sync_timeout_allowance,
                "supported_response_time_analysis": False,
                "reason": "Self-suspension and unallocated kernel/callback/interference contexts."},
            "candidate_nonblocking": {
                "owner": owner, "worker": worker,
                "scenarios": rows,
                "assumptions": [
                    "Synthetic uniprocessor fully preemptive fixed-priority model only.",
                    "Proposed bounded nonblocking owner; worker execution after dequeue does not self-suspend.",
                    "At most one submission per owner release; enforced worker minimum interarrival; no burst catch-up.",
                    "Execution costs and jitter are unapproved manifest declarations.",
                    "Synthetic higher-priority periodic interference is a sensitivity parameter, not an actual native context.",
                    "Cooperative system workqueue, IRQs, callbacks, scheduling and actual workload must be reconciled."]},
            "static_queue_storage": queue_rows,
            "static_queue_backing_bytes": sum(q["backing_bytes"] for q in queue_rows),
            "static_queue_object_bytes": sum(q["object_bytes"] for q in queue_rows),
            "resource_verdict": "OPEN_NO_PHYSICAL_OR_RUNTIME_MEASUREMENT",
            "timing_verdict": "OPEN_NO_APPROVED_BOUNDS"}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--link-report", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--source-root", type=Path, default=ROOT,
                   help="checkout of the exact link evidence commit")
    a = p.parse_args()
    try:
        link_report = load(a.link_report)
        root = a.source_root.resolve()
        m = loads(committed_source(root, link_report["evidence_commit"],
                                   "config/targets/native-sim-companion.json"))
        result = evaluate(m, link_report)
        atomic_write(a.out, canonical(result))
        print(dumps({"status": result["status"],
                          "retained": result["retained_synchronous"],
                          "static_queue_backing_bytes": result["static_queue_backing_bytes"],
                          "static_queue_object_bytes": result["static_queue_object_bytes"],
                          "scenarios": result["candidate_nonblocking"]["scenarios"]}, sort_keys=True))
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as error:
        p.exit(1, "Rejected: " + str(error) + "\n")


if __name__ == "__main__":
    main()
