"""Report preparation gaps; never interpret candidate status as release approval."""
import argparse
import csv
import json
from pathlib import Path
import re
from itertools import combinations
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "docs/requirements-v2"

def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))

def report():
    z = rows(DIR / "Z12.csv")
    reviews = rows(DIR / "REVIEW-PLAN.csv")
    scopes = rows(DIR / "SCOPE-DICTIONARY.csv")
    coverage = rows(DIR / "STAKEHOLDER-COVERAGE.csv")
    mappings = rows(ROOT / "requirements/CURRENT-IMPLEMENTATION.csv")
    ports = rows(ROOT / "requirements/PORT-PROGRESS.csv")
    manifest = json.loads((DIR / "CANDIDATE.json").read_text(encoding="utf-8"))
    ids = {r["ID"] for r in z}
    for inventory in (reviews, mappings):
        if len(inventory) != len(ids) or {r["Requirement_ID"] for r in inventory} != ids:
            raise ValueError("review or implementation inventory mismatch")
    # Lexical similarity is triage only: it neither establishes semantic
    # equivalence nor proves the absence of overlap or contradiction.
    stop = {"zarc", "shall", "the", "and", "for", "with", "each", "from",
            "under", "selected", "provide", "that", "into", "where"}
    def words(text):
        return set(re.findall(r"[a-z0-9]+", text.lower())) - stop
    candidates = [(r, words(r["Requirement"])) for r in z if r["Level"] == "L3"]
    pairs = []
    for (a, aa), (b, bb) in combinations(candidates, 2):
        if a["Domain"] != b["Domain"] or not aa | bb:
            continue
        overlap = len(aa & bb) / len(aa | bb)
        if overlap >= 0.35:
            pairs.append({"first": a["ID"], "second": b["ID"],
                          "lexical_similarity": round(overlap, 3)})
    pairs.sort(key=lambda p: (-p["lexical_similarity"], p["first"], p["second"]))
    return {
        "candidate_status": manifest["status"],
        "freeze_eligible": False,
        "freeze_blockers": [
            "F0 provenance and source licensing disposition",
            "F1 independent stakeholder review",
            "F2 independent per-requirement semantic decisions",
            "F3 scoped feasibility and licensed-standards review",
            "F4 canonical migration and approved scope evaluation",
            "F5 accountable approval and exact-revision release evidence",
            "F6 controlled publication not started"
        ],
        "requirements": len(z),
        "review_status": dict(Counter(r["Independent_review"] for r in reviews)),
        "implementation_evidence": dict(Counter(r["Evidence"] for r in z)),
        "scope_review_status": dict(Counter(r["Review_status"] for r in scopes)),
        "stakeholder_entries": len(coverage),
        "public_evidence_entries": sum(r["Evidence_status"] != "UNASSESSED" for r in coverage),
        "unassessed_groups": [r["Organization_or_group"] for r in coverage if r["Evidence_status"] == "UNASSESSED"],
        "implementation_mapping": dict(Counter(r["Mapping_status"] for r in mappings)),
        "unmapped_by_work_package": dict(Counter(r["Work_package"] for r in mappings if r["Mapping_status"] == "UNMAPPED")),
        "incoming_port_dispositions": dict(Counter(r["Progress"] for r in ports)),
        "lexical_overlap_triage_only": pairs,
        "qualification_asserted": False
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-ready", action="store_true",
                        help="fail closed; this preparation tool cannot authorize release")
    args = parser.parse_args()
    result = report()
    print(json.dumps(result, indent=2))
    return 1 if args.require_ready else 0

if __name__ == "__main__":
    raise SystemExit(main())
