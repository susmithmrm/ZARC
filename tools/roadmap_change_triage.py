# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Project predefined roadmap change exercises onto an exact candidate trace."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
TABLES = {
    "SOURCES.csv": "ID", "NEEDS.csv": "ID", "ALTERNATIVES.csv": "ID",
    "NEED-TRACE.csv": "Need_ID", "Z12.csv": "ID",
}
# Exercise inputs only; these do not assert that a real change occurred.
CASES = (
    {"id": "provider-obsolescence", "trigger": "PROVIDER_OBSOLESCENCE",
     "source": "E49", "need": "N02", "alternatives": ["B02"],
     "proposal": "REUSE", "rationale": "Evaluate a maintained upstream replacement and re-run portability evidence."},
    {"id": "changed-standard", "trigger": "STANDARD_CHANGE",
     "source": "E20", "need": "N11", "alternatives": ["B06"],
     "proposal": "DEFER", "rationale": "Keep the approved exchange version; assess lawful access and round-trip semantics before migration."},
    {"id": "new-stakeholder-need", "trigger": "STAKEHOLDER_NEED",
     "source": "E88", "need": "N12", "alternatives": ["B02"],
     "proposal": "DEVELOP", "rationale": "Explore only a bounded setup-evidence experiment if upstream reuse does not cover the need."},
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def table(name, raw):
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8")), strict=True)
    key = TABLES[name]
    require(reader.fieldnames and key in reader.fieldnames
            and len(reader.fieldnames) == len(set(reader.fieldnames)), f"invalid {name} header")
    rows = {}
    for row in reader:
        require(None not in row and None not in row.values(), f"invalid {name} row")
        require(row[key] and row[key] not in rows, f"invalid {name} identity")
        rows[row[key]] = row
    require(rows, f"empty {name}")
    return rows


def refs(value):
    return set(filter(None, value.split(";")))


def report(raw, revision):
    require(type(revision) is str and re.fullmatch(r"[a-f0-9]{40}", revision), "exact revision required")
    require(set(raw) == set(TABLES), "source table set mismatch")
    sources, needs, alts, need_trace, z12 = (table(n, raw[n]) for n in TABLES)
    rows = []
    for case in CASES:
        nid, sid = case["need"], case["source"]
        require(nid in needs and nid in need_trace and sid in sources, "unknown exercise provenance")
        require(sid in refs(needs[nid]["Source_IDs"]), "source does not support selected need trace")
        source = sources[sid]
        trace = need_trace[nid]
        linked = refs(trace["L2_outcomes"]) | refs(trace["L3_requirements"])
        require(linked and linked <= z12.keys(), "unresolved requirement trace")
        require(linked == {k for k, row in z12.items() if nid in refs(row["Need_links"])},
                "incomplete reverse need trace")
        options, option_req = [], set()
        for aid in case["alternatives"]:
            require(aid in alts, "unknown alternative")
            alt = alts[aid]
            ar = refs(alt["Requirement_links"])
            require(ar and ar <= z12.keys() and refs(alt["Source_IDs"]) <= sources.keys(),
                    "unresolved alternative trace")
            option_req |= ar
            options.append({"id": aid, "name": alt["Alternative"],
                            "existing_disposition": alt["Disposition"],
                            "assessment_limit": alt["Differentiation_and_verification"]})
        if case["trigger"] != "STAKEHOLDER_NEED":
            require(any(sid in refs(alts[aid]["Source_IDs"]) for aid in case["alternatives"]),
                    "technical source not linked to any selected alternative")
        rows.append({
            **{k: case[k] for k in ("id", "trigger", "need", "proposal", "rationale")},
            "hypothetical": True, "actual_change_confirmed": False, "decision_review": "OPEN",
            "source": {"id": sid, "title": source["Source"], "url": source["URL"],
                       "limit": source["Observation_and_limit"]},
            "alternatives": options, "direct_need_requirements": sorted(linked),
            "alternative_requirements": sorted(option_req),
            "potential_review_requirements": [
                {"id": rid, "scope": z12[rid]["Scope"], "owner_label": z12[rid]["Owner"]}
                for rid in sorted(linked | option_req)],
            "mandatory_core_change": "UNASSESSED",
            "baseline_change_authorized": False,
        })
    return {"schema": 1, "revision": revision, "cases": rows,
            "input_sha256": {n: hashlib.sha256(raw[n]).hexdigest() for n in sorted(raw)},
            "status": "HYPOTHETICAL_TRIAGE_ONLY"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    git = ["git", "--no-replace-objects", "-C", str(ROOT)]
    try:
        revision = subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip()
        tables = {n: subprocess.check_output([*git, "show", f"{revision}:docs/requirements-v2/{n}"])
                  for n in TABLES}
        print(json.dumps(report(tables, revision), sort_keys=True, indent=2))
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as error:
        parser.exit(2, str(error) + "\n")


if __name__ == "__main__":
    main()
