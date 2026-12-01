# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Check all outstanding mapping work against a committed planning snapshot."""
import argparse
from collections import Counter
import hashlib
from pathlib import Path
import re
import subprocess

from evidence_io import atomic_write, dumps, loads
from m03_gap_inventory import inventory
from swe2_native_evidence import git_output
from verification_categories import exact, require, text

ROOT = Path(__file__).resolve().parents[1]
PLAN = "docs/detailed-design/m03-remaining-closure-plan.json"
WORKSTREAMS = {"ALLOCATION_REQUIRED", "PHYSICAL_BENCH", "PROVIDER_PEER_REQUIRED",
               "INDEPENDENT_APPROVAL_REQUIRED", "REPOSITORY_ENGINEERING"}


def records(report):
    result = {}
    for row in report["records"]:
        rid = row["requirement"]
        require(rid not in result, "duplicate inventory identity")
        result[rid] = row
    return result


def audit(plan, reference, current):
    exact(plan, ("schema", "reference_commit", "status", "records"), "closure plan")
    require(type(plan["schema"]) is int and plan["schema"] == 1, "invalid plan schema")
    require(plan["status"] == "CLOSURE_PLAN_NOT_ACCEPTED", "unsupported plan status")
    require(plan["reference_commit"] == reference["commit"], "reference identity mismatch")
    require(reference["input_sha256"]["baseline"] == current["input_sha256"]["baseline"],
            "baseline changed; reconcile plan through controlled change")
    before, after = records(reference), records(current)
    require(set(before) == set(after), "requirement membership changed")
    expected = {rid for rid, row in before.items() if row["mapping"] != "CANDIDATE_BOTH"}
    remaining = {rid for rid, row in after.items() if row["mapping"] != "CANDIDATE_BOTH"}
    require(remaining <= expected, "new mapping gaps outside planning snapshot")
    require(isinstance(plan["records"], list), "invalid planning collection")
    by_id = {}
    for row in plan["records"]:
        exact(row, ("id", "workstream", "next_action", "required_evidence"), "planning row")
        rid = row["id"]
        require(isinstance(rid, str) and rid in expected and rid not in by_id,
                "unexpected/duplicate planning identity")
        require(isinstance(row["workstream"], str) and row["workstream"] in WORKSTREAMS,
                "unknown workstream")
        require(text(row["next_action"]) and text(row["required_evidence"]),
                "missing action or required evidence")
        by_id[rid] = row
    require(set(by_id) == expected, "incomplete planning coverage")
    counts, outstanding = Counter(), Counter()
    result = []
    for rid, row in sorted(by_id.items()):
        status = after[rid]
        counts[row["workstream"]] += 1
        if rid in remaining:
            outstanding[row["workstream"]] += 1
        result.append({**row, "owner_role": status["owner_role"],
                       "primary_component": status["primary_component"],
                       "verification_id": status["verification_id"],
                       "acceptance_criterion": status["acceptance_criterion"],
                       "current_mapping": status["mapping"],
                       "trace_status": status["trace_status"],
                       "canonical_verdict": status["canonical_verdict"],
                       "remaining_mapping_gap": rid in remaining})
    return {"schema": 1, "status": "CLOSURE_PLAN_TRACKED_NOT_ACCEPTED",
            "reference_commit": reference["commit"], "current_commit": current["commit"],
            "planned_mapping_gaps": len(expected), "remaining_mapping_gaps": len(remaining),
            "candidate_mappings_added_since_reference": len(expected - remaining),
            "workstreams": dict(sorted(counts.items())),
            "remaining_by_workstream": {k: outstanding[k] for k in sorted(counts)},
            "records": result, "approval_asserted": False, "limitations": [
                "Workstreams and next actions are planning proposals, not approved applicability or named assignments.",
                "A candidate source/test mapping does not establish implementation completeness or acceptance.",
                "Physical evidence, independent review, selected provider access and approved allocations remain separate.",
            ]}


def report_for(root, revision):
    current = inventory(root, revision)
    raw = git_output(root, "cat-file", "blob", current["commit"] + ":" + PLAN)
    plan = loads(raw)
    require(isinstance(plan, dict), "invalid plan")
    ref = plan.get("reference_commit")
    require(isinstance(ref, str) and re.fullmatch(r"[0-9a-f]{40}", ref), "invalid reference commit")
    git_output(root, "merge-base", "--is-ancestor", ref, current["commit"])
    result = audit(plan, inventory(root, ref), current)
    result["plan_sha256"] = hashlib.sha256(raw).hexdigest()
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--revision", default="HEAD")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        result = report_for(args.root.resolve(), args.revision)
        atomic_write(args.out, dumps(result, sort_keys=True, indent=2) + "\n")
    except (OSError, ValueError, TypeError, KeyError, subprocess.CalledProcessError) as error:
        parser.exit(1, "Rejected: " + str(error) + "\n")
    print(dumps({key: result[key] for key in ("status", "planned_mapping_gaps",
                "remaining_mapping_gaps", "candidate_mappings_added_since_reference")},
                sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
