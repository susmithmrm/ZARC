# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""VER-012 normalized structural-coverage audit, not a qualification gate."""
import argparse
import hashlib
from pathlib import Path
import re
import sys

from evidence_io import dumps, loads, read_bytes
from verification_categories import exact, require, text

METRICS = {"statement", "branch", "mcdc", "function"}
IDENTITY = ("schema", "commit", "configuration", "build_sha256")
MAX_COUNT = (1 << 63) - 1


def integer(value, low=0, high=MAX_COUNT):
    return type(value) is int and low <= value <= high


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(record, expected, extra, label):
    exact(record, (*IDENTITY, *extra), label)
    require(type(record["schema"]) is int and record["schema"] == 1, label + ": schema")
    require(all(record[key] == expected[key] for key in IDENTITY[1:]),
            label + ": build/configuration/revision mismatch")


def key(row):
    require(text(row["unit"]) and row["unit"].strip() == row["unit"],
            "invalid unit identifier")
    require(isinstance(row["metric"], str) and row["metric"] in METRICS,
            "unsupported coverage metric")
    return row["unit"], row["metric"]


def audit(plan, execution, coverage, build, execution_sha256):
    exact(plan, (*IDENTITY, "scope_ref", "required"), "plan")
    require(isinstance(plan["commit"], str) and re.fullmatch(r"[0-9a-f]{40}", plan["commit"]),
            "invalid commit")
    require(text(plan["configuration"]) and text(plan["scope_ref"]), "missing scope/configuration")
    expected = {"commit": plan["commit"], "configuration": plan["configuration"],
                "build_sha256": digest(build)}
    identity(plan, expected, ("scope_ref", "required"), "plan")
    identity(execution, expected, ("tests",), "execution")
    identity(coverage, expected, ("execution_sha256", "measurements"), "coverage")
    require(bool(build), "empty build artifact")
    require(coverage["execution_sha256"] == execution_sha256, "test snapshot mismatch")
    require(isinstance(plan["required"], list) and 0 < len(plan["required"]) <= 100000,
            "empty/invalid coverage scope")
    required = {}
    for row in plan["required"]:
        exact(row, ("unit", "metric", "minimum_basis_points", "test_ids"), "scope row")
        k = key(row)
        require(k not in required, "duplicate scope row")
        require(integer(row["minimum_basis_points"], 1, 10000), "invalid coverage threshold")
        ids = row["test_ids"]
        require(isinstance(ids, list) and bool(ids) and all(text(x) for x in ids)
                and len(set(ids)) == len(ids), "invalid required tests")
        required[k] = row
    require(isinstance(execution["tests"], list), "invalid execution collection")
    outcomes = {}
    for row in execution["tests"]:
        exact(row, ("id", "status"), "test outcome")
        require(text(row["id"]) and row["id"] not in outcomes, "duplicate/invalid test ID")
        require(row["status"] in ("PASS", "FAIL", "NOT_RUN", "SKIPPED"), "invalid test outcome")
        outcomes[row["id"]] = row["status"]
    require(isinstance(coverage["measurements"], list), "invalid measurements")
    measures = {}
    for row in coverage["measurements"]:
        exact(row, ("unit", "metric", "covered", "total", "test_ids", "exclusions"), "measurement")
        k = key(row)
        require(k in required and k not in measures, "unexpected/duplicate measurement")
        require(integer(row["total"], 1) and integer(row["covered"], 0, row["total"]),
                "invalid coverage counts")
        ids = row["test_ids"]
        require(isinstance(ids, list) and bool(ids) and all(text(x) for x in ids)
                and len(set(ids)) == len(ids), "invalid measurement tests")
        require(isinstance(row["exclusions"], list), "invalid exclusions")
        seen = set()
        for item in row["exclusions"]:
            exact(item, ("id", "rationale", "review_ref"), "exclusion")
            require(text(item["id"]) and item["id"] not in seen and text(item["rationale"])
                    and isinstance(item["review_ref"], str), "invalid/duplicate exclusion")
            seen.add(item["id"])
        measures[k] = row
    findings, records = [], []
    for k, scope in sorted(required.items()):
        label = " / ".join(k)
        row = measures.get(k)
        entry = {"unit": k[0], "metric": k[1],
                 "minimum_basis_points": scope["minimum_basis_points"],
                 "required_tests": scope["test_ids"]}
        if row is None:
            entry["measurement"] = None
            findings.append(label + ": missing measurement")
        else:
            entry["measurement"] = row
            entry["coverage_basis_points_floor"] = row["covered"] * 10000 // row["total"]
            if row["covered"] * 10000 < scope["minimum_basis_points"] * row["total"]:
                findings.append(label + ": coverage below declared minimum")
            if not set(scope["test_ids"]) <= set(row["test_ids"]):
                findings.append(label + ": missing required test attribution")
            for item in row["exclusions"]:
                findings.append(label + ": exclusion requires review: " + item["id"])
            for test in sorted(set(row["test_ids"])):
                if outcomes.get(test) != "PASS":
                    findings.append(label + ": attributed test not recorded PASS: " + test)
        for test in sorted(scope["test_ids"]):
            if outcomes.get(test) != "PASS":
                findings.append(label + ": required test not recorded PASS: " + test)
        records.append(entry)
    return {"schema": 1, "requirement": "ZARC-VER-012",
            "status": "CANDIDATE_COVERAGE_NOT_ACCEPTED", **expected,
            "scope_ref": plan["scope_ref"], "records": records, "open_findings": findings,
            "within_declared_scope": not findings, "approval_asserted": False,
            "limitations": [
                "Scope, normalized counters and test outcomes are supplied declarations, not authenticated instrumentation or execution.",
                "Build bytes and execution snapshot hashes are reconciled; commit and scope approval remain external.",
                "All exclusions remain open and are never subtracted from the reported denominator.",
                "Actual independent coverage acquisition, assurance allocation and approval remain required.",
            ]}


def audit_tool_validation(plan, observations):
    """ADOPT-033: reconcile declared tool-use validation, never assign qualification."""
    exact(plan, ("schema", "status", "commit", "configuration", "tools"), "tool plan")
    require(type(plan["schema"]) is int and plan["schema"] == 1 and
            plan["status"] == "CANDIDATE_NOT_ACCEPTED", "invalid tool plan")
    require(isinstance(plan["commit"], str) and re.fullmatch(r"[0-9a-f]{40}", plan["commit"])
            and text(plan["configuration"]), "invalid tool plan identity")
    require(isinstance(plan["tools"], list) and 0 < len(plan["tools"]) <= 256,
            "invalid tool inventory")
    expected = {}
    tools = {}
    findings = []
    for tool in plan["tools"]:
        exact(tool, ("id", "version", "artifact_sha256", "intended_use", "impact_rationale",
                     "detection_rationale", "owner_role", "assessment_ref", "cases"), "tool")
        tid = tool["id"]
        require(text(tid) and tid not in tools, "duplicate or invalid tool identity")
        require(all(text(tool[k]) for k in ("version", "intended_use", "impact_rationale",
                    "detection_rationale", "owner_role")), "incomplete intended-use record")
        require(isinstance(tool["artifact_sha256"], str)
                and re.fullmatch(r"[0-9a-f]{64}", tool["artifact_sha256"]),
                "invalid tool artifact identity")
        require(tool["assessment_ref"] is None or text(tool["assessment_ref"]),
                "invalid assessment reference")
        if tool["assessment_ref"] is None:
            findings.append(tid + ": assessment unavailable")
        require(isinstance(tool["cases"], list) and 0 < len(tool["cases"]) <= 128,
                "invalid tool validation case inventory")
        kinds = set()
        for case in tool["cases"]:
            exact(case, ("id", "kind", "procedure_ref", "expected"), "validation case")
            require(text(case["id"]) and (tid, case["id"]) not in expected,
                    "duplicate or invalid validation case")
            require(case["kind"] in ("POSITIVE", "NEGATIVE", "BOUNDARY"),
                    "invalid validation case kind")
            require(text(case["procedure_ref"]) and text(case["expected"]),
                    "incomplete validation case")
            kinds.add(case["kind"])
            expected[(tid, case["id"])] = case
        require(kinds == {"POSITIVE", "NEGATIVE", "BOUNDARY"},
                "missing validation case category")
        tools[tid] = tool
    require(isinstance(observations, list) and len(observations) <= len(expected),
            "invalid validation observations")
    actual = {}
    for row in observations:
        exact(row, ("tool", "case", "version", "artifact_sha256", "commit", "configuration",
                    "status", "actual", "evidence_sha256"), "tool observation")
        require(text(row["tool"]) and text(row["case"]), "invalid observation identity")
        key = (row["tool"], row["case"])
        require(key in expected and key not in actual, "unexpected or duplicate observation")
        tool = tools[key[0]]
        require(row["version"] == tool["version"] and
                row["artifact_sha256"] == tool["artifact_sha256"] and
                row["commit"] == plan["commit"] and row["configuration"] == plan["configuration"],
                "tool observation identity mismatch")
        require(row["status"] in ("RECORDED", "UNAVAILABLE"), "unsupported observation status")
        if row["status"] == "RECORDED":
            require(text(row["actual"]) and isinstance(row["evidence_sha256"], str) and
                    re.fullmatch(r"[0-9a-f]{64}", row["evidence_sha256"]),
                    "missing supplied observation evidence")
        else:
            require(row["actual"] is None and row["evidence_sha256"] is None,
                    "unavailable observation asserts evidence")
        actual[key] = row
    records = []
    for key, case in sorted(expected.items()):
        row = actual.get(key)
        comparable = row is not None and row["status"] == "RECORDED"
        match = row["actual"] == case["expected"] if comparable else None
        if match is not True:
            findings.append(":".join(key) + (": mismatch" if comparable else ": missing observation"))
        records.append({"tool": key[0], "case": case, "observation": row,
                        "declared_result_matches": match})
    return {"schema": 1, "status": "TOOL_VALIDATION_CANDIDATE_NOT_ACCEPTED",
            "commit": plan["commit"], "configuration": plan["configuration"],
            "tools": [tools[k] for k in sorted(tools)], "records": records,
            "open_findings": findings, "approval_asserted": False,
            "qualification_asserted": False, "evidence_authenticity_verified": False,
            "independent_review_asserted": False}


def audit_files(plan, execution, coverage, build):
    raw_plan = read_bytes(plan)
    raw_execution = read_bytes(execution)
    raw_coverage = read_bytes(coverage)
    report = audit(loads(raw_plan.decode("utf-8")), loads(raw_execution.decode("utf-8")),
                   loads(raw_coverage.decode("utf-8")), read_bytes(build), digest(raw_execution))
    report.update(plan_sha256=digest(raw_plan), execution_sha256=digest(raw_execution),
                  coverage_sha256=digest(raw_coverage))
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("plan", "execution", "coverage", "build"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        report = audit_files(args.plan, args.execution, args.coverage, args.build)
    except (OSError, ValueError, TypeError) as error:
        print("Rejected:", error, file=sys.stderr)
        return 2
    print(dumps(report, sort_keys=True, indent=2))
    return 0 if report["within_declared_scope"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
