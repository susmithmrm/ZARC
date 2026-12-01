# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""VER-011 candidate coverage audit; not a release or acceptance gate."""
import argparse
import hashlib
from pathlib import Path
import re
import sys

from evidence_io import dumps, loads, read_bytes
from verify_evidence import read_csv_snapshot, BASELINE_FIELDS, TRACE_FIELDS

CATEGORIES = ("positive", "negative", "boundary")
BASELINE = "docs/architecture/12-Requirements-Verification.csv"
ROOT = Path(__file__).resolve().parents[1]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def exact(record, fields, label):
    require(isinstance(record, dict) and set(record) == set(fields),
            label + ": unexpected fields")


def text(value):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= 4096


def index_baseline(raw):
    rows = read_csv_snapshot(raw, BASELINE)
    require(bool(rows) and set(rows[0]) == set(BASELINE_FIELDS), "invalid baseline columns")
    by_id = {}
    for row in rows:
        rid = row["ID"]
        require(text(rid) and rid.strip() == rid and rid not in by_id, "duplicate/invalid requirement")
        by_id[rid] = row
    return by_id


def audit(base, plan, commit, configuration):
    require(isinstance(base, dict) and bool(base), "empty baseline")
    require(isinstance(commit, str) and re.fullmatch(r"[0-9a-f]{40}", commit), "invalid commit")
    require(text(configuration), "missing configuration")
    exact(plan, ("schema", "commit", "configuration", "requirements"), "plan")
    require(type(plan["schema"]) is int and plan["schema"] == 1, "invalid schema")
    require(plan["commit"] == commit and plan["configuration"] == configuration, "identity mismatch")
    require(isinstance(plan["requirements"], list) and len(plan["requirements"]) <= len(base),
            "invalid requirement collection")
    by_id = {}
    for row in plan["requirements"]:
        exact(row, ("id", "verification", "scope", "scope_rationale", "scope_review_ref",
                    "categories"), "requirement")
        rid = row["id"]
        require(isinstance(rid, str) and rid in base and rid not in by_id, "unknown/duplicate requirement")
        require(row["verification"] == base[rid]["Verification_ID"], rid + ": wrong verification")
        require(row["scope"] in ("CANDIDATE_SOFTWARE", "EXTERNAL_OR_UNRESOLVED"),
                rid + ": unsupported scope")
        require(text(row["scope_rationale"]), rid + ": missing scope rationale")
        require(isinstance(row["scope_review_ref"], str), rid + ": invalid scope review reference")
        require(isinstance(row["categories"], dict)
                and set(row["categories"]) <= set(CATEGORIES), rid + ": invalid category collection")
        if row["scope"] == "EXTERNAL_OR_UNRESOLVED":
            require(not row["categories"], rid + ": unresolved scope must not assert coverage")
        by_id[rid] = row
    records = []
    issues = []
    for rid, canonical in sorted(base.items()):
        row = by_id.get(rid)
        entry = {"id": rid, "verification": canonical["Verification_ID"],
                 "acceptance": canonical["Acceptance"], "scope": "UNDECLARED",
                 "categories": {}, "canonical_verdict": canonical["Evidence"]}
        if row is None:
            issues.append(rid + ": missing scope and categories")
        else:
            entry["scope"] = row["scope"]
            entry["scope_rationale"] = row["scope_rationale"]
            entry["scope_review_ref"] = row["scope_review_ref"]
            if row["scope"] == "EXTERNAL_OR_UNRESOLVED":
                issues.append(rid + ": scope unresolved or external; no exclusion asserted")
            else:
                for category in CATEGORIES:
                    item = row["categories"].get(category)
                    if item is None:
                        entry["categories"][category] = {"status": "MISSING"}
                        issues.append(rid + ": missing " + category)
                        continue
                    require(isinstance(item, dict), rid + ": invalid category")
                    status = item.get("status")
                    if status == "CANDIDATE_TEST":
                        exact(item, ("status", "test_id", "procedure", "expected"), category)
                        require(all(text(item[k]) for k in ("test_id", "procedure", "expected")),
                                rid + ": incomplete candidate test")
                    elif status == "EXCLUSION_PROPOSED":
                        exact(item, ("status", "rationale", "review_ref"), category)
                        require(text(item["rationale"]) and isinstance(item["review_ref"], str),
                                rid + ": incomplete exclusion")
                        issues.append(rid + ": " + category + " exclusion requires accountable review")
                    else:
                        raise ValueError(rid + ": unsupported category status")
                    entry["categories"][category] = dict(item)
        records.append(entry)
    return {"schema": 1, "requirement": "ZARC-VER-011", "commit": commit,
            "configuration": configuration, "status": "CANDIDATE_AUDIT_NOT_ACCEPTED",
            "baseline_count": len(base), "records": records, "open_findings": issues,
            "candidate_categories_complete": not issues, "approval_asserted": False,
            "limitations": [
                "Scope and test references are caller declarations, not approved applicability or executed tests.",
                "Proposed exclusions remain open even with a supplied review reference.",
                "No test result, independent review, formal acceptance or release gate is established.",
            ]}


# A deliberately limited local exchange profile, not a ReqIF implementation.
EXCHANGE_PROFILE = "zarc-requirement-links-v1"
EXCHANGE_FIELDS = ("id", "parent", "design", "verification", "method",
                   "canonical_verdict", "trace_status", "candidate_code", "candidate_tests")
EXCHANGE_OMISSIONS = {"baseline": ["Profiles", "Requirement", "Acceptance", "Gate", "Owner", "Status"],
                      "trace": ["Acceptance", "Open_evidence"]}


def export_requirement_links(baseline_raw, trace_raw, commit):
    """SUP-014: derive a local read-only exchange fixture from public registers."""
    require(isinstance(commit, str) and re.fullmatch(r"[0-9a-f]{40}", commit),
            "invalid exchange revision")
    base = index_baseline(baseline_raw)
    trace = read_csv_snapshot(trace_raw, "trace exchange")
    require(bool(trace) and set(trace[0]) == set(TRACE_FIELDS), "invalid trace columns")
    by_id = {}
    for row in trace:
        rid = row["Requirement"]
        require(rid in base and rid not in by_id, "unknown or duplicate trace ID")
        source = base[rid]
        require((row["Design"], row["Verification"], row["Method"], row["Acceptance"]) ==
                (source["Design_ref"], source["Verification_ID"], source["Method"], source["Acceptance"]),
                rid + ": canonical links differ")
        require(source["Evidence"] == "NOT RUN" and row["Status"] in ("OPEN", "PARTIAL_OPEN"),
                rid + ": unsupported verdict for candidate exchange")
        require(text(row["Open_evidence"]), rid + ": missing open evidence")
        by_id[rid] = dict(zip(EXCHANGE_FIELDS, (rid, source["Parent"], row["Design"],
            row["Verification"], row["Method"], source["Evidence"], row["Status"],
            row["Candidate_code"], row["Candidate_tests"])))
    require(set(by_id) == set(base), "incomplete trace membership")
    return {"schema": 1, "profile": EXCHANGE_PROFILE, "revision": commit,
            "baseline_sha256": hashlib.sha256(baseline_raw).hexdigest(),
            "trace_sha256": hashlib.sha256(trace_raw).hexdigest(),
            "omitted_fields": {key: list(value) for key, value in EXCHANGE_OMISSIONS.items()},
            "records": [by_id[rid] for rid in sorted(by_id)]}


def audit_requirement_exchange(baseline_raw, trace_raw, commit, returned):
    """Check returned JSON data without trusting or importing it into Z12."""
    expected = export_requirement_links(baseline_raw, trace_raw, commit)
    require(isinstance(returned, dict), "invalid exchange envelope")
    required = set(expected)
    missing = required - set(returned)
    require(not missing, "missing exchange envelope fields")
    unsupported = ["envelope:" + key for key in sorted(set(returned) - required)]
    require(type(returned["schema"]) is int and returned["schema"] == 1,
            "unsupported exchange schema")
    for key in required - {"records", "schema"}:
        require(returned[key] == expected[key], "exchange identity or omission mismatch: " + key)
    rows = returned["records"]
    require(isinstance(rows, list) and len(rows) == len(expected["records"]),
            "exchange membership count mismatch")
    by_id = {row["id"]: row for row in expected["records"]}
    seen = set()
    for row in rows:
        require(isinstance(row, dict) and set(EXCHANGE_FIELDS) <= set(row),
                "missing exchange record fields")
        rid = row["id"]
        require(isinstance(rid, str) and rid in by_id and rid not in seen,
                "unknown or duplicate returned ID")
        seen.add(rid)
        for key in EXCHANGE_FIELDS:
            require(row[key] == by_id[rid][key], rid + ": exchange field changed: " + key)
        unsupported.extend(rid + ":" + key for key in sorted(set(row) - set(EXCHANGE_FIELDS)))
    return {"schema": 1, "profile": EXCHANGE_PROFILE, "revision": commit,
            "status": "CANDIDATE_EXCHANGE_NOT_ACCEPTED", "records": len(seen),
            "supported_fields_match": True, "unsupported_fields": sorted(unsupported),
            "omitted_fields": expected["omitted_fields"],
            "complete_profile_round_trip": not unsupported,
            "independent_consumer_verified": False, "external_format_conformance_asserted": False,
            "canonical_write_performed": False, "approval_asserted": False}


def audit_files(baseline, plan, commit, configuration):
    raw_base, raw_plan = read_bytes(baseline), read_bytes(plan)
    report = audit(index_baseline(raw_base), loads(raw_plan.decode("utf-8")), commit, configuration)
    report.update(baseline_sha256=hashlib.sha256(raw_base).hexdigest(),
                  plan_sha256=hashlib.sha256(raw_plan).hexdigest())
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, default=ROOT / BASELINE)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--configuration", required=True)
    args = parser.parse_args(argv)
    try:
        report = audit_files(args.baseline, args.plan, args.commit, args.configuration)
    except (OSError, ValueError, TypeError) as error:
        print("Rejected:", error, file=sys.stderr)
        return 2
    print(dumps(report, sort_keys=True, indent=2))
    return 0 if report["candidate_categories_complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
