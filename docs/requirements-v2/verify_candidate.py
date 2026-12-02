"""Structural candidate verification; deliberately not semantic acceptance."""
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
DIR = ROOT / "docs/requirements-v2"
PUBLISHED = "c0bd2c392af986df052a8f0bfbf2a965702c7801"
PRIOR = "8dffc36cd7d1453dbbcb7b5aea5a2b372dc6a308"
OLD_PATH = "docs/architecture/12-Requirements-Verification.csv"
FILES = ["Z12.csv", "NEEDS.csv", "SOURCES.csv", "RECONCILIATION.csv",
         "PROPOSAL-DISPOSITIONS.csv", "SCOPE-DICTIONARY.csv",
         "STAKEHOLDER-COVERAGE.csv", "ALTERNATIVES.csv", "NEED-TRACE.csv",
         "REVIEW-PLAN.csv"]

def require(condition, message):
    if not condition:
        raise ValueError(message)

def read_csv(data):
    reader = csv.DictReader(io.StringIO(data))
    require(reader.fieldnames and len(set(reader.fieldnames)) == len(reader.fieldnames), "invalid header")
    rows = list(reader)
    require(rows and all(None not in row and None not in row.values() for row in rows), "invalid CSV shape")
    return rows

def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True)

def split(value):
    return value.split(";") if value else []

def unique(rows, key):
    result = {row[key]: row for row in rows}
    require(len(result) == len(rows) and all(result), "duplicate or empty " + key)
    return result

def refs(value, index, label, required=True):
    ids = split(value)
    require((ids or not required) and len(ids) == len(set(ids)) and set(ids) <= set(index), label)
    return set(ids)

def load():
    return ({name: read_csv((DIR / name).read_text(encoding="utf-8")) for name in FILES},
            read_csv(git("show", PUBLISHED + ":" + OLD_PATH)),
            read_csv(git("show", PRIOR + ":" + OLD_PATH)))

def validate(tables, published, prior):
    z = unique(tables["Z12.csv"], "ID")
    needs = unique(tables["NEEDS.csv"], "ID")
    sources = unique(tables["SOURCES.csv"], "ID")
    ledger = unique(tables["RECONCILIATION.csv"], "Predecessor_ID")
    old = unique(published, "ID")
    prev = unique(prior, "ID")
    scopes = unique(tables["SCOPE-DICTIONARY.csv"], "Scope")
    trace = unique(tables["NEED-TRACE.csv"], "Need_ID")
    review = unique(tables["REVIEW-PLAN.csv"], "Requirement_ID")
    require(set(old) == set(prev) == set(ledger), "predecessor inventory mismatch")
    require(set(trace) == set(needs) and set(review) == set(z), "derived trace/review inventory mismatch")
    unique(list(z.values()), "Verification_ID")
    require(len({" ".join(r["Requirement"].casefold().split()) for r in z.values()}) == len(z),
            "duplicate normalized statement")
    l2 = {k for k,r in z.items() if r["Level"] == "L2"}
    l3 = {k for k,r in z.items() if r["Level"] == "L3"}
    require(l2 and l3 and l2 | l3 == set(z), "invalid hierarchy")
    require(set(scopes) == {r["Scope"] for r in z.values()}, "scope dictionary mismatch")
    for s in sources.values():
        require(s["URL"].startswith("https://") and s["Observation_and_limit"].strip(), "source provenance missing")
    for n in needs.values():
        refs(n["Source_IDs"], sources, n["ID"] + " sources")
    for k,r in z.items():
        require(all(r[f].strip() for f in r if f != "Predecessor_IDs"), k + " blank field")
        require(r["Review_status"] == "CANDIDATE" and r["Evidence"] == "NOT RUN", k + " unsupported promotion")
        refs(r["Need_links"], needs, k + " needs")
        refs(r["Predecessor_IDs"], old, k + " predecessor", False)
        require(r["Parent"] == "MISSION" if k in l2 else r["Parent"] in l2, k + " invalid parent")
        if k in l3:
            require(r["Domain"] == z[r["Parent"]]["Domain"], k + " domain mismatch")
        require(review[k]["Owner"] == r["Owner"] and review[k]["Independent_review"] == "OPEN"
                and review[k]["Implementation_evidence"] == "NOT RUN", k + " review mismatch")
    for k in l2:
        require(any(r["Parent"] == k for r in z.values()), k + " no allocated child")
    for k,n in needs.items():
        for level, field in [(l2,"L2_outcomes"),(l3,"L3_requirements")]:
            expected = {i for i in level if k in split(z[i]["Need_links"])}
            require(expected and refs(trace[k][field], z, k + " trace") == expected, k + " incomplete reverse trace")
    for k,r in ledger.items():
        require(r["Published_commit"] == PUBLISHED and r["Prior_candidate_commit"] == PRIOR, k + " source changed")
        primary = r["Primary_successor"]
        successors = refs(r["All_successors"], z, k + " successors")
        require(primary in successors, k + " primary missing")
        require(successors == {i for i,a in z.items() if k in split(a["Predecessor_IDs"])}, k + " reverse mismatch")
        require(old[k]["Acceptance"] in z[primary]["Acceptance"] and prev[k]["Acceptance"] in z[primary]["Acceptance"],
                k + " acceptance text lost")
        for a,b in [("Parent","Predecessor_objective"),("Profiles","Predecessor_applicability"),
                    ("Design_ref","Predecessor_design_ref"),("Verification_ID","Predecessor_verification_ID"),
                    ("Method","Predecessor_method"),("Gate","Predecessor_gate"),("Owner","Predecessor_owner")]:
            require(old[k][a] == r[b], k + " predecessor metadata changed: " + a)
        require(r["Primary_scope"] == z[primary]["Scope"] and r["Rationale"].strip(), k + " scope/rationale mismatch")
        require(r["Independent_review"] == "OPEN" and r["Evidence"] == "NOT RUN", k + " unsupported disposition")
        if k not in z:
            require(r["Disposition"] == "RETIRED_CONSOLIDATED", k + " unaccounted retirement")
    for k,r in unique(tables["PROPOSAL-DISPOSITIONS.csv"],"Initial_proposal_ID").items():
        require(r["Successor_ID"] in z and r["Reason"].strip(), k + " proposal orphan")
        require(r["Disposition"] in {"RETAINED","CONSOLIDATED"}, k + " unknown proposal disposition")
    for k,r in unique(tables["ALTERNATIVES.csv"],"ID").items():
        refs(r["Source_IDs"],sources,k + " alternative sources")
        refs(r["Requirement_links"],z,k + " alternative requirements")
    companies = unique(tables["STAKEHOLDER-COVERAGE.csv"],"Organization_or_group")
    for k,r in companies.items():
        if r["Evidence_status"] == "UNASSESSED":
            require(not r["Source_IDs"] and not r["Need_links"],k + " unassessed claim")
        else:
            refs(r["Source_IDs"],sources,k + " company sources")
            refs(r["Need_links"],needs,k + " company needs")
    return {"requirements":len(z),"L2":len(l2),"L3":len(l3),"predecessors":len(old),
            "new_ids":len(set(z)-set(old)),"retired_ids":len(set(old)-set(z)),
            "needs":len(needs),"sources":len(sources),"scopes":len(scopes),
            "stakeholder_entries":len(companies),
            "public_evidence_entries":sum(r["Evidence_status"]!="UNASSESSED" for r in companies.values()),
            "alternatives":len(tables["ALTERNATIVES.csv"])}

def verify_manifest(counts):
    manifest = json.loads((DIR / "CANDIDATE.json").read_text(encoding="utf-8"))
    require(manifest["version"] == "2.0.0" and manifest["status"] == "PREPARATION_NOT_FROZEN", "invalid candidate status")
    require(manifest["published_predecessor"] == PUBLISHED and manifest["prior_candidate"] == PRIOR, "manifest source mismatch")
    require(git("rev-parse","requirements-v1.1.0^{commit}").strip() == PUBLISHED, "published tag moved")
    require(manifest["counts"] == counts, "manifest counts differ from derived records")
    expected = set(FILES) | {"REQUIREMENTS-MODEL.md","FREEZE-GATES.md","verify_candidate.py","test_verify_candidate.py"}
    require(set(manifest["git_blobs"]) == expected, "candidate manifest inventory mismatch")
    for name,oid in manifest["git_blobs"].items():
        data = (DIR/name).read_bytes()
        digest = hashlib.sha1(("blob %d" % len(data)).encode()+b"\0"+data).hexdigest()
        require(digest == oid, "candidate file changed: "+name)

if __name__ == "__main__":
    result = validate(*load())
    verify_manifest(result)
    print(json.dumps({"structural_validation":"PASS","semantic_review":"OPEN","counts":result},indent=2))
