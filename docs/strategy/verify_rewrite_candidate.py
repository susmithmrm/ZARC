# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Check exact structural retention of the proposed requirements rewrite.

This is not a semantic review or a release gate for an approved baseline.
"""
import csv
import io
import subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "c0bd2c392af986df052a8f0bfbf2a965702c7801"
CANONICAL = "docs/architecture/12-Requirements-Verification.csv"
CANDIDATE = "docs/strategy/Z12-REWRITE-CANDIDATE.csv"
INVENTORY = "docs/strategy/Z12-INDUSTRY-REVIEW-INVENTORY.csv"
FIELDS = ["ID", "Parent", "Profiles", "Requirement", "Design_ref",
          "Verification_ID", "Method", "Acceptance", "Gate", "Owner",
          "Status", "Evidence"]
EXTENSIONS = {"ZARC-" + item for item in (
    "RT-001", "VER-017", "SUP-015", "ADOPT-030", "ADOPT-077",
    "ADOPT-042", "ADOPT-081", "ADOPT-082",
)}
PRESERVE = set(FIELDS) - {"Requirement", "Acceptance", "Status"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def table(text, expected_fields=None):
    reader = csv.DictReader(io.StringIO(text))
    if expected_fields is not None:
        require(reader.fieldnames == expected_fields, "Unexpected CSV schema")
    rows = list(reader)
    require(all(None not in row and None not in row.values() for row in rows),
            "Malformed CSV row")
    require(len(rows) == 267, "Expected 267 records")
    require(len({row["ID"] for row in rows}) == len(rows), "Duplicate ID")
    return {row["ID"]: row for row in rows}


def main():
    source_text = subprocess.check_output(
        ["git", "-C", str(ROOT), "show", f"{BASE}:{CANONICAL}"],
        text=True, encoding="utf-8")
    source = table(source_text, FIELDS)
    candidate = table((ROOT / CANDIDATE).read_text(encoding="utf-8"), FIELDS)
    inventory = table((ROOT / INVENTORY).read_text(encoding="utf-8"))
    require(source.keys() == candidate.keys() == inventory.keys(),
            "Source, successor and inventory IDs differ")
    require(len({row["Verification_ID"] for row in candidate.values()}) == 267,
            "Duplicate verification IDs")
    require(len({" ".join(row["Requirement"].casefold().split())
                 for row in candidate.values()}) == 267,
            "Duplicate normalized statements")
    extended = set()
    for rid, prior in source.items():
        new = candidate[rid]
        review = inventory[rid]
        require(all(new[field] == prior[field] for field in PRESERVE),
                f"{rid}: metadata or evidence changed")
        require(new["Requirement"] != prior["Requirement"] and
                "shall" in new["Requirement"].casefold(),
                f"{rid}: no normative rewrite")
        require(new["Status"] == "DRAFT" and new["Evidence"] == "NOT RUN",
                f"{rid}: invalid draft status")
        require(new["Acceptance"].startswith(prior["Acceptance"]),
                f"{rid}: original acceptance not retained verbatim")
        if new["Acceptance"] != prior["Acceptance"]:
            extended.add(rid)
        require(review["Source_commit"] == BASE and
                review["Successor_ID"] == rid and
                review["Statement_rewrite"] == "REWRITTEN" and
                review["Metadata_preservation"] == "EXACT" and
                review["Semantic_disposition"] in {"INTERNAL_REVIEW_CORRECTED", "INTERNAL_REVIEW_RETAINED"} and
                review["Independent_review"] == "OPEN" and
                review["Review_disposition"] == "INTERNAL_COMPARISON_COMPLETE_EXTERNAL_REVIEW_OPEN",
                f"{rid}: inconsistent review ledger")
        expected = "EXACT_PLUS_EXTENSION" if rid in EXTENSIONS else "EXACT"
        require(review["Acceptance_preservation"] == expected,
                f"{rid}: acceptance ledger mismatch")
    require(extended == EXTENSIONS, "Unexpected acceptance extensions")
    counts = Counter(row["Link_class"] for row in inventory.values())
    require(counts == {"DIRECT_REPRESENTATIVE": 140,
                       "DERIVED_ENGINEERING_ALLOCATION": 127},
            "Unexpected need trace distribution")
    print("PASS: 267 rewritten IDs, 259 exact and 8 extended acceptance fields; "
          "all original acceptance text and preserved metadata intact.")
    print("OPEN: independent semantic review, formal freeze and implementation acceptance.")


if __name__ == "__main__":
    main()
