# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Validate a synthetic vulnerability-response drill without external side effects."""
import argparse
from pathlib import Path
import sys

from evidence_io import atomic_write, dumps, loads, read_bytes_confined

ROOT = Path(__file__).resolve().parents[1]
STAGES = ("intake", "scope", "triage", "notification", "remediation", "closure")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def validate(case):
    require(isinstance(case, dict), "drill case must be an object")
    required = {"schema", "case_id", "synthetic", "scenario", "reporting_channel",
                "affected_releases", "stages", "external_notifications_sent"}
    require(set(case) == required, "drill case has missing or unknown fields")
    require(type(case["schema"]) is int and case["schema"] == 1, "unsupported drill schema")
    require(isinstance(case["case_id"], str) and case["case_id"].startswith("SYNTH-"),
            "case identity must be synthetic")
    require(case["synthetic"] is True, "real advisories are not accepted by this drill")
    for key in ("scenario", "reporting_channel"):
        require(isinstance(case[key], str) and case[key].strip(), "missing " + key)
    releases = case["affected_releases"]
    require(isinstance(releases, list) and releases and
            all(isinstance(item, str) and item.strip() for item in releases),
            "affected release decision is required")
    require(len(releases) == len(set(releases)), "duplicate affected release")
    require(case["external_notifications_sent"] is False,
            "synthetic drill must not send external notifications")
    stages = case["stages"]
    require(isinstance(stages, list) and len(stages) == len(STAGES),
            "all response stages are required")
    names = []
    decisions = {}
    for item in stages:
        require(isinstance(item, dict) and set(item) == {"name", "decision"},
                "each stage must contain only name and decision")
        name, decision = item["name"], item["decision"]
        require(isinstance(name, str) and isinstance(decision, str) and decision.strip(),
                "stage name and decision are required")
        names.append(name)
        decisions[name] = decision.strip()
    require(tuple(names) == STAGES, "response stages are missing, duplicated, or out of order")
    return {
        "schema": 1,
        "status": "SYNTHETIC_DRILL_VALIDATED_NOT_INCIDENT_EVIDENCE",
        "case_id": case["case_id"],
        "stage_order": list(STAGES),
        "decisions": decisions,
        "affected_releases": releases,
        "external_notifications_sent": False,
        "limitations": [
            "This validates a synthetic response record; it does not process a real report.",
            "No external notification, patch, disclosure, or repository setting is changed.",
            "Maintainer channel availability and accountable response review require human confirmation.",
        ],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path,
                        default=Path("tests/fixtures/security/synthetic-advisory.json"))
    parser.add_argument("--out", type=Path)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        source = (root / args.input).resolve()
        require(source.is_relative_to(root), "input escapes repository root")
        case = loads(read_bytes_confined(root, source).decode("utf-8"))
        report = validate(case)
        if args.out:
            target = (root / args.out).resolve()
            require(target.is_relative_to(root), "output escapes repository root")
            atomic_write(target, dumps(report, sort_keys=True, indent=2) + "\n")
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(2, "Rejected: " + str(error) + "\n")
    print(dumps({"status": report["status"], "case_id": report["case_id"],
                 "external_notifications_sent": False}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
