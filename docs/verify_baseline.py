# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Validate the canonical Z12 structure and its derived design records."""
from pathlib import Path
import csv
import json
import re

ROOT = Path(__file__).resolve().parents[1]
ARCH = ROOT / "docs/architecture"


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert rows and all(None not in row and None not in row.values() for row in rows), path
    return rows


def unique(rows, key):
    values = [row[key] for row in rows]
    assert len(set(values)) == len(values), key
    return set(values)


req = read(ARCH / "12-Requirements-Verification.csv")
alloc = read(ARCH / "realization/17-Development-Allocation.csv")
trace = read(ROOT / "docs/REQUIREMENT-TRACE.csv")
findings = read(ARCH / "15-Review-Findings.csv")
ids = unique(req, "ID")
assert len(req) == len(alloc) == len(trace)
assert ids == unique(alloc, "Requirement") == unique(trace, "Requirement")
unique(req, "Verification_ID")
unique(findings, "ID")
assert all(all(row.values()) and "shall" in row["Requirement"].casefold() for row in req)
assert len({" ".join(row["Requirement"].casefold().split()) for row in req}) == len(req)
by_id = {row["ID"]: row for row in req}
for row in alloc:
    r = by_id[row["Requirement"]]
    assert (row["Design"], row["Responsible role"], row["Acceptance condition"], row["Verification ID"]) == (
        r["Design_ref"], r["Owner"], r["Acceptance"], r["Verification_ID"]
    ), row["Requirement"]
for row in trace:
    r = by_id[row["Requirement"]]
    assert (row["Design"], row["Verification"], row["Method"], row["Acceptance"]) == (
        r["Design_ref"], r["Verification_ID"], r["Method"], r["Acceptance"]
    ), row["Requirement"]
for finding in findings:
    assert all("ZARC-" + key in ids for key in finding["Requirement_suffixes"].split(";")), finding["ID"]
selection = (ARCH / "09-Verification-Engineering.md").read_text(encoding="utf-8")
predicates = re.findall(r"(?m)^\| `([^`]+)` \|", selection)
assert len(predicates) == len(set(predicates))
assert set(predicates) == {row["Profiles"] for row in req}
for path in ("CMakePresets.json", "ZARC.code-workspace", ".vscode/tasks.json"):
    json.loads((ROOT / path).read_text(encoding="utf-8-sig"))
print(f"PASS: {len(req)} requirements, {len(findings)} findings, {len(predicates)} applicability expressions; derived records synchronized")

# Frozen requirements metadata is distinct from implementation acceptance.
assert all(row["Status"] == "BASELINED" for row in req)
