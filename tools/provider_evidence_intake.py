"""Offline intake of provider-peer evidence for the 20 remaining mapping gaps.

This is evidence reconciliation, not a provider, protocol implementation,
test executor, release gate, security mechanism or independent approval.
Use authorized, nonconfidential evidence only.
"""
import hashlib
import re
from collections import Counter

from evidence_io import dumps, loads
from verification_categories import exact, require, text, index_baseline
from verify_evidence import read_csv_snapshot, TRACE_FIELDS

REFERENCE = "00be22ae6f7b9cd6883e5b2b6d09b1be61c19907"
GROUPS = {
    "NETWORK_AND_SERVICE": {
        "ZARC-CON-019": ("PROFILE_SELECTION", "BENIGN_PEER_REPORT", "BOUNDARY_AND_RESOURCE_REPORT"),
        "ZARC-CON-020": ("APPROVED_SCOPE", "BENIGN_PEER_REPORT", "LIFECYCLE_AND_RESOURCE_REPORT"),
        "ZARC-CON-021": ("VERSIONED_SERVICE_SCOPE", "AVAILABILITY_LIFECYCLE_REPORT", "INDEPENDENT_PEER_REPORT"),
        "ZARC-CON-027": ("VERSIONED_ADAPTER_SCOPE", "PLACEMENT_AND_CORE_INDEPENDENCE_REVIEW", "COMPATIBILITY_REPORT"),
        "ZARC-CON-029": ("APPROVED_PROTECTION_SCOPE", "INDEPENDENT_CONFORMANCE_REPORT", "ASR_010_ASSUMPTIONS_REVIEW"),
        "ZARC-NET-005": ("PHYSICAL_INTERFACE_SCOPE", "INDEPENDENT_PEER_REPORT", "AVAILABILITY_REPORT"),
        "ZARC-ADOPT-012": ("ALLOCATED_ROLE_AND_PROFILE", "PHYSICAL_PEER_REPORT", "SCHEDULE_AND_LIFECYCLE_REPORT"),
        "ZARC-ADOPT-015": ("ALLOCATED_TIMING_POLICY", "INDEPENDENT_MEASUREMENT_REPORT", "SYNC_LOSS_DISPOSITION_REVIEW"),
    },
    "ENGINEERING_EXCHANGE": {
        "ZARC-SVC-014": ("AUTHORIZED_ENGINEERING_SCOPE", "INDEPENDENT_CLIENT_REPORT", "CONFIGURATION_POLICY_REVIEW"),
        "ZARC-ADOPT-017": ("VERSIONED_CATALOG_SCOPE", "INDEPENDENT_CLIENT_REPORT", "MAPPING_AND_UNAVAILABLE_REVIEW"),
        "ZARC-ADOPT-020": ("PINNED_RELEASE_AND_CONTRACT", "INDEPENDENT_INTEGRATION_REPORT"),
        "ZARC-CON-033": ("VERSIONED_EXPORT_SCOPE", "UNIT_AND_LOSS_REVIEW", "INDEPENDENT_CONSUMER_REPORT"),
    },
    "HOST_AND_HARDWARE": {
        "ZARC-HOST-011": ("RESOURCE_ALLOCATION_REVIEW", "DEVICE_RESET_AND_FAILURE_DOMAIN_REVIEW", "ACTUAL_INTEGRATION_REPORT"),
        "ZARC-ASR-012": ("VENDOR_ASSUMPTIONS_REVIEW", "APPROVED_DIAGNOSTIC_SCOPE", "BENIGN_STATUS_REPORT"),
        "ZARC-ASR-013": ("INDEPENDENT_PROTECTION_OWNERSHIP_REVIEW", "MONITOR_SCOPE_REVIEW", "BENCH_STATUS_REPORT"),
    },
    "SECURITY_AND_MODEL_ASSURANCE": {
        "ZARC-NET-011": ("APPROVED_PROVIDER_AND_POLICY_REVIEW", "INDEPENDENT_CONFORMANCE_REPORT", "TIMING_AND_UNAVAILABLE_REVIEW"),
        "ZARC-ASR-005": ("RESPONSIBILITY_AND_PROVIDER_REVIEW", "AUTHORIZED_LIFECYCLE_EVIDENCE", "INDEPENDENT_AUDIT_REVIEW"),
        "ZARC-ASR-014": ("APPROVED_PROVIDER_SCOPE", "INDEPENDENT_COMPATIBILITY_REPORT", "RESOURCE_AND_POLICY_REVIEW"),
        "ZARC-ASR-026": ("APPROVED_TARGET_TRUST_REVIEW", "AUTHORIZED_PHYSICAL_VERIFICATION_REPORT", "RECOVERY_ASSUMPTIONS_REVIEW"),
        "ZARC-ADOPT-061": ("APPROVED_MODEL_PROVIDER_SCOPE", "IDENTITY_AND_RESOURCE_REVIEW", "AUTHORIZED_VERIFICATION_REPORT"),
    },
}
MAX_SNAPSHOT = 2 * 1024 * 1024
MAX_ARTIFACT = 2 * 1024 * 1024
MAX_TOTAL_ARTIFACTS = 32 * 1024 * 1024
ALLOCATION_FIELDS = ("provider", "version", "configuration", "scope_ref",
                     "specification_ref", "owner_ref", "independent_peer_ref",
                     "review_ref")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def label(value):
    return text(value) and value == value.strip()


def snapshot(raw, name):
    require(isinstance(raw, bytes) and 0 < len(raw) <= MAX_SNAPSHOT,
            "invalid snapshot: " + name)
    return raw


def reference_index(baseline_raw, trace_raw):
    baseline = index_baseline(snapshot(baseline_raw, "baseline"))
    rows = read_csv_snapshot(snapshot(trace_raw, "trace"), "reference trace")
    trace = {}
    for row in rows:
        exact(row, TRACE_FIELDS, "trace row")
        rid = row["Requirement"]
        require(rid in baseline and rid not in trace, "unknown or duplicate trace ID")
        canonical = baseline[rid]
        require(tuple(row[k] for k in ("Design", "Verification", "Method", "Acceptance"))
                == tuple(canonical[k] for k in ("Design_ref", "Verification_ID", "Method", "Acceptance")),
                "canonical trace mismatch: " + rid)
        require(row["Status"] in ("OPEN", "PARTIAL_OPEN") and text(row["Open_evidence"])
                and canonical["Status"] == "BASELINED" and canonical["Evidence"] == "NOT RUN",
                "unsupported disposition: " + rid)
        trace[rid] = row
    require(set(trace) == set(baseline), "incomplete reference trace")
    expected = {rid for group in GROUPS.values() for rid in group}
    gaps = {rid for rid, row in trace.items()
            if not row["Candidate_code"] and not row["Candidate_tests"]
            and row["Open_evidence"].startswith("Open allocation class: PROVIDER_PEER_REQUIRED;")}
    require(gaps == expected, "reference provider scope differs; reconcile snapshot before use")
    return baseline


def empty_intake(group, baseline_raw, trace_raw):
    """Produce canonical empty snapshots without inventing selections or evidence."""
    require(isinstance(group, str) and group in GROUPS, "unknown work group")
    reference_index(baseline_raw, trace_raw)
    plan = {"schema": 1, "status": "CANDIDATE_NOT_ACCEPTED",
            "reference_commit": REFERENCE, "group": group,
            "baseline_sha256": sha(baseline_raw), "trace_sha256": sha(trace_raw),
            "allocations": [{"id": rid, **dict.fromkeys(ALLOCATION_FIELDS)}
                            for rid in sorted(GROUPS[group])]}
    plan_raw = dumps(plan, sort_keys=True, indent=2).encode("utf-8")
    observations = {"schema": 1, "group": group,
                    "allocation_sha256": sha(plan_raw), "records": []}
    return plan_raw, dumps(observations, sort_keys=True, indent=2).encode("utf-8")


def audit(group, baseline_raw, trace_raw, allocation_raw, observations_raw, artifacts):
    """Compare declared references and supplied bytes; never authenticate provenance."""
    require(isinstance(group, str) and group in GROUPS, "unknown work group")
    cases = GROUPS[group]
    baseline = reference_index(baseline_raw, trace_raw)
    plan = loads(snapshot(allocation_raw, "allocation").decode("utf-8"))
    observed = loads(snapshot(observations_raw, "observations").decode("utf-8"))
    exact(plan, ("schema", "status", "reference_commit", "group", "baseline_sha256",
                 "trace_sha256", "allocations"), "allocation")
    require(type(plan["schema"]) is int and plan["schema"] == 1
            and plan["status"] == "CANDIDATE_NOT_ACCEPTED"
            and plan["reference_commit"] == REFERENCE and plan["group"] == group
            and plan["baseline_sha256"] == sha(baseline_raw)
            and plan["trace_sha256"] == sha(trace_raw), "allocation identity mismatch")
    require(isinstance(plan["allocations"], list) and len(plan["allocations"]) == len(cases),
            "incomplete allocation inventory")
    allocations = {}
    for row in plan["allocations"]:
        exact(row, ("id", *ALLOCATION_FIELDS), "provider allocation")
        rid = row["id"]
        require(label(rid) and rid in cases and rid not in allocations, "invalid allocation ID")
        require(all(row[k] is None or label(row[k]) for k in ALLOCATION_FIELDS),
                "invalid allocation reference")
        allocations[rid] = row
    require(set(allocations) == set(cases), "missing allocation")
    exact(observed, ("schema", "group", "allocation_sha256", "records"), "observations")
    require(type(observed["schema"]) is int and observed["schema"] == 1
            and observed["group"] == group and observed["allocation_sha256"] == sha(allocation_raw),
            "observation identity mismatch")
    max_cases = sum(len(items) for items in cases.values())
    require(isinstance(observed["records"], list) and len(observed["records"]) <= max_cases,
            "invalid observation count")
    require(isinstance(artifacts, dict) and len(artifacts) <= max_cases
            and all(digest(k) and isinstance(v, bytes) and 0 < len(v) <= MAX_ARTIFACT
                    for k,v in artifacts.items()), "invalid artifact inventory")
    require(sum(len(v) for v in artifacts.values()) <= MAX_TOTAL_ARTIFACTS, "artifact budget exceeded")
    require(all(sha(v) == k for k,v in artifacts.items()), "artifact digest mismatch")
    results, used = {}, set()
    for row in observed["records"]:
        exact(row, ("id", "case", "provider", "version", "configuration", "status",
                    "expected_ref", "observed_ref", "artifact_sha256"), "case observation")
        rid, case = row["id"], row["case"]
        require(label(rid) and rid in cases and label(case) and case in cases[rid]
                and (rid, case) not in results, "unexpected or duplicate case")
        require(all(row[k] == allocations[rid][k] for k in ("provider","version","configuration")),
                "case provider identity mismatch")
        require(row["status"] in ("DECLARED_MATCH","DECLARED_MISMATCH","UNAVAILABLE","NOT_RUN"),
                "unsupported result status")
        if row["status"] in ("DECLARED_MATCH","DECLARED_MISMATCH"):
            require(all(label(row[k]) for k in ("provider","version","configuration",
                                                 "expected_ref","observed_ref"))
                    and digest(row["artifact_sha256"]), "incomplete declared observation")
            used.add(row["artifact_sha256"])
        else:
            require(row["observed_ref"] is None and row["artifact_sha256"] is None
                    and (row["expected_ref"] is None or label(row["expected_ref"])),
                    "nonexecuted case asserts observation")
        results[(rid,case)] = row
    require(set(artifacts) <= used, "unallocated artifact bytes")

    output, counts = [], Counter()
    for rid in sorted(cases):
        allocation = allocations[rid]
        missing = [k for k in ALLOCATION_FIELDS if allocation[k] is None]
        findings = ["MISSING_ALLOCATION:" + k for k in missing]
        case_rows = []
        for case in cases[rid]:
            row = results.get((rid,case))
            state = "MISSING" if row is None else row["status"]
            linked = row is not None and row["artifact_sha256"] in artifacts
            if state != "DECLARED_MATCH":
                findings.append(case + ":" + state)
            if state in ("DECLARED_MATCH","DECLARED_MISMATCH") and not linked:
                findings.append(case + ":ARTIFACT_BYTES_UNAVAILABLE")
            case_rows.append({"case":case,"state":state,"supplied_artifact_matches_digest":linked})
            counts[state] += 1
        output.append({"id":rid,"verification":baseline[rid]["Verification_ID"],
                       "canonical_acceptance":baseline[rid]["Acceptance"],"owner_role":baseline[rid]["Owner"],
                       "allocation":allocation,"cases":case_rows,"findings":findings,
                       "canonical_verdict":"NOT RUN","acceptance_asserted":False})
    return {"schema":1,"status":"PROVIDER_EVIDENCE_INTAKE_NOT_ACCEPTED","group":group,
            "reference_commit":REFERENCE,"baseline_sha256":sha(baseline_raw),
            "trace_sha256":sha(trace_raw),"allocation_sha256":sha(allocation_raw),
            "observations_sha256":sha(observations_raw),"requirements":output,
            "case_counts":dict(sorted(counts.items())),
            "requirements_with_missing_or_mismatched_declarations":sum(bool(r["findings"]) for r in output),
            "actual_provider_execution_verified":False,"independent_review_verified":False,
            "artifact_provenance_verified":False,"conformance_asserted":False,
            "approval_asserted":False}
