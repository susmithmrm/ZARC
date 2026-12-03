# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Project the existing canonical candidate tables into a traceable public evidence register."""
import csv
from datetime import date
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
TABLES = {
    "STAKEHOLDER-COVERAGE.csv": ("Organization_or_group", "Region", "Roles",
                                "Source_IDs", "Evidence_status", "Need_links", "Next_evidence_gap"),
    "NEEDS.csv": ("ID", "Stakeholder_need", "Roles", "Source_IDs", "Evidence_kind", "Desired_outcome"),
    "SOURCES.csv": ("ID", "Source", "URL", "Evidence_kind", "Observation_and_limit"),
}
BASIS = {
    "PUBLIC_BENCHMARK": ("BENCHMARK_INFERENCE",),
    "VENDOR_CASE": ("BENCHMARK_INFERENCE",),
    "PUBLIC_PROBLEM": ("DOCUMENTED_PUBLIC_PROBLEM",),
    "PUBLIC_PROBLEM_AND_BENCHMARK": ("DOCUMENTED_PUBLIC_PROBLEM", "BENCHMARK_INFERENCE"),
    "STANDARD_AND_BENCHMARK": ("PUBLIC_CONTEXT", "BENCHMARK_INFERENCE"),
    "STANDARD_CONTEXT": ("PUBLIC_CONTEXT",),
    "SURVEY_AND_PROVIDER": ("PUBLIC_CONTEXT",),
    "PUBLIC_SURVEY": ("PUBLIC_CONTEXT",),
    "HORIZON": ("PUBLIC_CONTEXT",),
    "UNASSESSED": ("UNAVAILABLE",),
}
# Only preserve sector clues explicitly present in source-table role labels.
SECTOR_LABELS = {
    "agriculture": "agriculture", "agriculture standards ecosystem": "agriculture",
    "commercial": "commercial vehicles", "commercial OEM": "commercial vehicles",
    "construction": "construction", "factory": "manufacturing",
    "multistage": "multistage", "service": "vehicle service",
}
EXACT_DATE = re.compile(r"(?<!\d)(\d{4}-\d{2}-\d{2})(?!\d)")
REVISION = re.compile(r"[a-f0-9]{40}\Z")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def table(name, raw):
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8")), strict=True)
    require(tuple(reader.fieldnames or ()) == TABLES[name], f"unexpected {name} header")
    rows = {}
    key = TABLES[name][0]
    for row in reader:
        require(None not in row and None not in row.values(), f"invalid {name} row")
        identity = row[key]
        require(identity.strip() and identity not in rows, f"duplicate or empty {name} identity")
        rows[identity] = row
    require(rows, f"empty {name}")
    return rows


def refs(value, inventory):
    ids = value.split(";") if value else []
    require(len(ids) == len(set(ids)) and set(ids) <= inventory.keys(), "invalid evidence reference")
    return ids


def source_date(title):
    hits = EXACT_DATE.findall(title)
    if len(hits) != 1:
        return None
    try:
        return date.fromisoformat(hits[0]).isoformat()
    except ValueError:
        return None


def build_register(raw, revision):
    require(type(revision) is str and REVISION.fullmatch(revision), "exact revision required")
    require(set(raw) == set(TABLES), "incomplete source tables")
    groups, needs, sources = (table(name, raw[name]) for name in TABLES)
    report = []
    for group, row in sorted(groups.items()):
        status = row["Evidence_status"]
        require(status in BASIS, "unknown or unapproved group evidence status")
        source_ids = refs(row["Source_IDs"], sources)
        need_ids = refs(row["Need_links"], needs)
        require(bool(source_ids) == bool(need_ids) == (status != "UNASSESSED"),
                "assessed group requires sources and needs; unassessed must not imply coverage")
        roles = row["Roles"].split(";")
        require(all(roles) and row["Region"].strip() and row["Next_evidence_gap"].strip(),
                "region, roles and open gap required")
        linked_needs = []
        for need_id in need_ids:
            n = needs[need_id]
            require(bool(n["Evidence_kind"].strip()), "need evidence kind absent")
            linked_needs.append({"id": need_id, "scope": "aggregate need, not group confirmation",
                                 "evidence_kind": n["Evidence_kind"],
                                 "source_ids": refs(n["Source_IDs"], sources)})
        citations = []
        for sid in source_ids:
            s = sources[sid]
            require(s["URL"].startswith("https://") and s["Observation_and_limit"].strip(),
                    "public source provenance incomplete")
            citations.append({"id": sid, "title": s["Source"], "url": s["URL"],
                              "source_date": source_date(s["Source"]),
                              "evidence_kind": s["Evidence_kind"],
                              "confidence_limit": s["Observation_and_limit"]})
        report.append({
            "group": group, "regions": row["Region"].split(";"), "roles": roles,
            "explicit_sector_labels": sorted({SECTOR_LABELS[r] for r in roles if r in SECTOR_LABELS}),
            "source_basis": list(BASIS[status]), "source_status": status,
            "sources": citations, "linked_needs": linked_needs,
            "partner_confirmation": "OPEN", "external_responsibility": "UNALLOCATED",
            "next_evidence_gap": row["Next_evidence_gap"],
        })
    return {"schema": 1, "revision": revision,
            "input_sha256": {name: hashlib.sha256(raw[name]).hexdigest() for name in sorted(raw)},
            "status": "CANDIDATE_PUBLIC_SOURCES_ONLY", "entries": report}


def main():
    revision = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()
    raw = {name: subprocess.check_output(
        ["git", "-C", str(ROOT), "show", f"{revision}:docs/requirements-v2/{name}"]) for name in TABLES}
    print(json.dumps(build_register(raw, revision), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
