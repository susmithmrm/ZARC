# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""SWE.2 A03 review aid; no new selection rules or applicability approval."""
import argparse
import copy
from collections import Counter
from pathlib import Path

from architecture_selection import blockers, evaluate, load, report
from evidence_io import atomic_write, dumps
from wp01_graph import canonical as encode


def review():
    model, requirements, catalog, original = load()
    # Do not revise the frozen record. Conservative review of the same inputs:
    # absence of the MCUboot manager does not establish absence of every
    # allocated trust-chain policy; lab-local encode/decode does not establish
    # external serialized-data selection.
    candidate = copy.deepcopy(original)
    deferred = {
        "capability.VERIFIED_BOOT": "No approved target trust-chain allocation; MCUboot manager flag alone is insufficient.",
        "capability.SERIALIZATION": "Lab-local codec exercise does not establish external serialized-data allocation.",
    }
    candidate["selection"]["facts"] = [
        fact for fact in candidate["selection"]["facts"] if fact["key"] not in deferred]
    result = report(model, requirements, catalog, candidate)
    rules = {rule["expression"]: rule for rule in model["rules"]}
    facts = {f["key"]: f for f in candidate["selection"]["facts"]}
    dependencies = sorted({key for rule in rules.values() for key in
                           rule["inputs"] + rule["conditional_facts"]}
                          | {d["when"] for rule in rules.values() for d in
                             rule["conditional_dependencies"]})
    req_map = {r["ID"]: r for r in requirements}
    for row in result["requirements"]:
        row["accountable_owner_role"] = req_map[row["requirement"]]["Owner"]
        row["decision"] = "OPEN_REQUIRES_APPROVED_SCOPE_AND_EVIDENCE"
    return {"status": "A03_REVIEW_NOT_ADMITTED",
            "baseline": model["baseline"],
            "source_review_commit": original["source_review_commit"],
            "candidate_fact_review": [
                {"key": key, "candidate_value": facts[key]["value"] if key in facts else None,
                 "evidence": facts[key]["evidence"] if key in facts else [],
                 "decision": "OPEN", "reason": deferred.get(key, "Requires approved scoped allocation."),
                 "affected_expressions": sorted(r["expression"] for r in rules.values()
                                                if key in r["inputs"] + r["conditional_facts"]
                                                or any(d["when"] == key for d in r["conditional_dependencies"]))}
                for key in dependencies],
            "expression_counts": dict(Counter(str(x) for x in result["expression_results"].values())),
            "expression_results": result["expression_results"],
            "dependency_blockers": result["dependency_blockers"],
            "requirements": result["requirements"],
            "note": "Candidate false is not approved N/A; all product and portfolio scope decisions remain OPEN."}


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args(argv)
    try:
        result = review()
        rendered = encode(result)
        atomic_write(a.out, rendered)
        print(dumps({"status": result["status"], "facts": len(result["candidate_fact_review"]),
                     "expressions": result["expression_counts"],
                     "requirements": len(result["requirements"])}, sort_keys=True))
    except (KeyError, TypeError, ValueError, OSError) as error:
        p.exit(1, "Rejected: " + str(error) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
