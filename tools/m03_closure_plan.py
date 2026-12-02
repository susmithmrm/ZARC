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
# Approved SUP.10 transition for the VER-017 acceptance-only change.
VER_017_BASELINE_TRANSITION = (
    "41875e8ed860c6cc1be526d24bb76bcb064b6bfc09bf7ba5f6aebc236ade0643",
    "aaa6271bae95ca52ae1970599143f9860ef470aa05585651828a2b27108bb5ca",
)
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
    transition = (reference["input_sha256"]["baseline"], current["input_sha256"]["baseline"])
    require(transition[0] == transition[1] or transition == VER_017_BASELINE_TRANSITION,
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



def review_worklist(current, planned, architecture):
    """Retain every open acceptance obligation, not just missing mappings.

    The output is a review preparation index. It does not create assignments,
    approvals, applicability decisions or independent review evidence.
    """
    rows = records(current)
    by_plan = {row["id"]: row for row in planned}
    queue = []
    counts, owners = Counter(), Counter()
    for rid, row in sorted(rows.items()):
        require(row["trace_status"] in ("OPEN", "PARTIAL_OPEN") and
                row["canonical_verdict"] == "NOT RUN", rid + ": unsupported acceptance disposition")
        require(text(row["open_evidence"]) and text(row["acceptance_criterion"]) and
                text(row["owner_role"]), rid + ": missing review obligation")
        require(row["mapping"] in ("CANDIDATE_BOTH", "CANDIDATE_PARTIAL", "UNMAPPED"),
                rid + ": invalid mapping disposition")
        require(isinstance(row["candidate_code"], list) and
                isinstance(row["candidate_tests"], list), rid + ": invalid source/test inventory")
        historical = by_plan.get(rid)
        state = "CANDIDATE_REVIEW_REQUIRED" if row["mapping"] == "CANDIDATE_BOTH" else "MAPPING_AND_REVIEW_REQUIRED"
        counts[state] += 1
        owners[row["owner_role"]] += 1
        queue.append({
            "requirement": rid, "owner_role": row["owner_role"],
            "primary_component": row["primary_component"],
            "verification_id": row["verification_id"],
            "acceptance_criterion": row["acceptance_criterion"],
            "candidate_code": row["candidate_code"],
            "candidate_tests": row["candidate_tests"],
            "mapping": row["mapping"], "review_state": state,
            "trace_status": row["trace_status"], "canonical_verdict": row["canonical_verdict"],
            "open_evidence": row["open_evidence"],
            "historical_workstream": historical["workstream"] if historical else None,
            "historical_next_action": historical["next_action"] if historical else None,
            "historical_required_evidence": historical["required_evidence"] if historical else None,
            "component_related_open_deviations": row["component_related_open_deviations"],
            "component_related_admission_gates": row["component_related_admission_gates"],
            "independent_review_asserted": False, "acceptance_asserted": False,
        })
    # Do not silently drop a finding merely because its source has a test or
    # because a candidate correction is described in the disposition.
    findings = architecture["review_findings"]
    require(isinstance(findings, list) and bool(findings), "missing review findings")
    known = set()
    review_findings = []
    for row in findings:
        fid = row["id"]
        require(isinstance(fid, str) and re.fullmatch(r"RF[0-9]{2}", fid) and fid not in known,
                "invalid or duplicate review finding")
        known.add(fid)
        require(row["status"] in ("OPEN", "CORRECTED_IN_RECORD") and
                all(text(row[k]) for k in ("severity", "owner_role", "finding", "required_disposition")),
                "invalid review finding disposition: " + fid)
        review_findings.append({k: row[k] for k in ("id", "status", "severity", "owner_role",
                                                     "finding", "required_disposition")})
    return {"schema": 1, "status": "REVIEW_WORKLIST_NOT_ACCEPTED",
            "commit": current["commit"], "input_sha256": current["input_sha256"],
            "requirements_pending_review": len(queue),
            "requirement_states": dict(sorted(counts.items())),
            "by_owner_role": dict(sorted(owners.items())),
            "requirements": queue,
            "admission_gates": current["admission_gates"],
            "open_deviations": current["open_deviations"],
            "review_findings": sorted(review_findings, key=lambda row: row["id"]),
            "open_review_findings": sum(row["status"] == "OPEN" for row in review_findings),
            "approval_asserted": False,
            "limitations": [
                "No mapping, execution result, scope allocation or owner role establishes acceptance.",
                "Historical workstream labels are planning references, not exclusive current blockers.",
                "The worklist includes mapped rows because candidate mappings do not discharge evidence obligations.",
                "Component-level links are review leads rather than approved dependencies.",
                "The worklist does not establish independence, physical qualification or product admission.",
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
    architecture_raw = git_output(root, "cat-file", "blob",
                                  current["commit"] + ":docs/detailed-design/architecture-completion.json")
    require(hashlib.sha256(architecture_raw).hexdigest() == current["input_sha256"]["architecture"],
            "architecture snapshot identity mismatch")
    result["review_worklist"] = review_worklist(current, result["records"], loads(architecture_raw))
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
