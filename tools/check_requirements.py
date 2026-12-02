"""Check integrated candidate and historical proposal mappings without promoting evidence."""
import csv
import io
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CANDIDATE = ROOT / "docs/requirements-v2"
PROPOSAL_COMMIT = "f792c72de8058618ee3e727af0b1635f07acd006"
sys.path.insert(0, str(CANDIDATE))
from verify_candidate import load, validate, verify_manifest

def require(condition, message):
    if not condition:
        raise ValueError(message)

def main():
    tables, published, prior = load()
    result = validate(tables, published, prior)
    verify_manifest(result)
    source = json.loads(subprocess.check_output(
        ["git", "-C", str(ROOT), "show", PROPOSAL_COMMIT + ":requirements/system.json"],
        text=True, encoding="utf-8"))
    by = {row["id"]: row for row in source}
    records = json.loads((ROOT / "requirements/proposal-reconciliation.json").read_text(encoding="utf-8"))
    require(len(records) == len(by) and {r["proposal_id"] for r in records} == set(by),
            "proposal inventory mismatch")
    ids = {row["ID"] for row in tables["Z12.csv"]}
    for r in records:
        original = by[r["proposal_id"]]
        require(r["source_commit"] == PROPOSAL_COMMIT, "proposal provenance changed")
        for a,b in [("statement","statement"),("applicability","applicability"),("verification","verification"),("candidate_paths","candidate")]:
            require(r[a] == original[b], "proposal obligation or candidate link lost: " + r["proposal_id"])
        require(r["requirements"] and set(r["requirements"]) <= ids, "unknown requirement mapping")
        require(r["disposition"] in {"ALLOCATED","PARTIAL_REVIEW","REFERENCE_TEST"} and r["rationale"],
                "missing proposal disposition")
        require(r["independent_review"] == "OPEN" and r["acceptance"] == "NOT RUN", "unsupported acceptance")
        for name in r["candidate_paths"]:
            path = (ROOT / name).resolve()
            require(path.is_relative_to(ROOT) and path.is_file(), "missing candidate source " + name)
    print(f"{result['requirements']} candidate requirements; {len(records)} historical proposals reconciled; no acceptance inferred")
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, TypeError, KeyError, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
