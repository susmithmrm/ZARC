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

def validate_allocations(requirements, proposals):
    def read(name):
        with (ROOT / "requirements" / name).open(encoding="utf-8", newline="") as stream:
            return list(csv.DictReader(stream))
    def unique(rows, key):
        result = {r[key]: r for r in rows}
        require(len(result) == len(rows) and all(result), "duplicate " + key)
        return result
    def parts(value):
        return value.split(";") if value else []
    def paths(value):
        for name in parts(value):
            path = (ROOT / name).resolve()
            require(path.is_relative_to(ROOT) and path.is_file(), "missing allocation path " + name)
    z = unique(requirements, "ID")
    alloc = unique(read("IMPLEMENTATION-ALLOCATION.csv"), "Requirement_ID")
    work = unique(read("WORK-PACKAGES.csv"), "ID")
    require(set(alloc) == set(z), "implementation allocation inventory mismatch")
    for key, row in alloc.items():
        req = z[key]
        require(row["Parent"] == req["Parent"] and row["Scope"] == req["Scope"]
                and row["Owner"] == req["Owner"] and row["Verification_ID"] == req["Verification_ID"]
                and row["Planned_gate"] == req["Planned_evidence_gate"], key + " allocation metadata mismatch")
        require(row["Evidence"] == "NOT RUN" and row["Independent_review"] == "OPEN"
                and row["Design_allocation_status"] == "DESIGN_ALLOCATION_CANDIDATE", key + " unsupported evidence")
        related = [p for p in proposals if key in p["requirements"]]
        expected = {p["proposal_id"] for p in related}
        candidate = {name for p in related for name in p["candidate_paths"]}
        require(set(parts(row["Proposal_links"])) == expected and set(parts(row["Candidate_paths"])) == candidate,
                key + " proposal/candidate mapping mismatch")
        require(row["Allocation_status"] == ("CANDIDATE_PATHS_REVIEW_REQUIRED" if candidate else "ALLOCATION_OPEN"),
                key + " unsupported allocation promotion")
        package = work.get(row["Work_package"])
        require(package is not None and package["Domain"] == req["Domain"]
                and row["Design_documents"] == package["Design_documents"], key + " work package mismatch")
        paths(row["Candidate_paths"])
        paths(row["Design_documents"])
    for key, row in work.items():
        expected = {i for i,a in alloc.items() if a["Work_package"] == key}
        require(expected and set(parts(row["Requirement_IDs"])) == expected, key + " reverse allocation mismatch")
        require(row["Review_status"] == "OPEN" and row["Evidence"] == "NOT RUN" and row["Exit_evidence"].strip(),
                key + " unsupported work package")
    with (ROOT / "docs/integration-disposition.csv").open(encoding="utf-8", newline="") as stream:
        incoming = {r["Path"]: r for r in csv.DictReader(stream) if r["Disposition"] == "PORT_OR_REVIEW_OPEN"}
    ports = unique(read("INCOMING-PORT-PLAN.csv"), "Path")
    require(set(incoming) == set(ports), "incoming port inventory mismatch")
    for key,row in ports.items():
        old = incoming[key]
        require(row["Main_blob"] == old["Main_blob"] and row["Prior_candidate_blob"] == old["Prior_candidate_blob"],
                key + " source identity mismatch")
        require(row["Work_package"] in work and row["Required_action"].strip()
                and row["Review_status"] == "OPEN" and row["Evidence"] == "NOT RUN", key + " invalid port disposition")

    current = unique(read("CURRENT-IMPLEMENTATION.csv"), "Requirement_ID")
    require(set(current) == set(z), "current implementation inventory mismatch")
    for key, row in current.items():
        prior = alloc[key]
        candidate = parts(row["Candidate_implementation_paths"])
        require(row["Work_package"] == prior["Work_package"]
                and row["Verification_ID"] == z[key]["Verification_ID"], key + " current trace mismatch")
        require(set(parts(prior["Candidate_paths"])) <= set(candidate), key + " lost candidate paths")
        require(len(candidate) == len(set(candidate)) and
                row["Mapping_status"] == ("CANDIDATE_PARTIAL" if candidate else "UNMAPPED"),
                key + " invalid candidate mapping")
        require(row["Scope_and_remaining_gap"].strip() and row["Evidence"] == "NOT RUN"
                and row["Independent_review"] == "OPEN", key + " unsupported current verdict")
        paths(row["Candidate_implementation_paths"])
    progress = unique(read("PORT-PROGRESS.csv"), "Incoming_path")
    require(set(progress) == set(ports), "port progress inventory mismatch")
    for key, row in progress.items():
        require(row["Work_package"] == ports[key]["Work_package"] and row["Progress"] in {
            "HISTORICAL_ONLY", "REPLACEMENT_CANDIDATE", "PARTIAL_FEATURE_PORT"},
            key + " invalid progress disposition")
        require(row["Current_replacement_paths"] and row["Remaining_gap"].strip()
                and row["Independent_review"] == "OPEN" and row["Evidence"] == "NOT RUN",
                key + " unsupported port verdict")
        paths(row["Current_replacement_paths"])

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
    validate_allocations(tables["Z12.csv"], records)
    print(f"{result['requirements']} candidate requirements; {len(records)} historical proposals reconciled; no acceptance inferred")
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, TypeError, KeyError, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
