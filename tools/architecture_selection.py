# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""SWE.2 candidate selection experiment; no product applicability approval."""
import argparse
import csv
from pathlib import Path

from evidence_io import atomic_write, dumps, load as load_json

ROOT = Path(__file__).resolve().parents[1]
REAL = ROOT / "docs/realization"


def evaluate(rule, facts):
    values = [facts.get(k) for k in rule["inputs"]]
    if not all(v is None or type(v) is bool for v in values):
        raise ValueError("selection facts must be boolean or unknown")
    op = rule["operator"]
    if op == "AND":
        return False if False in values else True if all(v is True for v in values) else None
    if op == "OR":
        return True if True in values else False if all(v is False for v in values) else None
    if op == "ASSIGNED_SCOPE":
        return True if values[0] is True else None
    if op == "FACT":
        return values[0]
    raise ValueError("unknown selection operator")


def blockers(rules, facts):
    verdicts = {key: evaluate(rule, facts) for key, rule in rules.items()}
    failures = set()
    for key, rule in rules.items():
        if verdicts[key] is not True:
            continue
        for dep in rule["prerequisites"]:
            if verdicts[dep] is not True:
                failures.add((key, dep))
        for fact in rule["conditional_facts"]:
            if facts.get(fact) is not True:
                failures.add((key, fact))
        for item in rule["conditional_dependencies"]:
            trigger = facts.get(item["when"])
            if trigger is None or (trigger is True and verdicts[item["require"]] is not True):
                failures.add((key, item["require"]))
    # Propagate blocked dependencies through selected rules until stable.
    while True:
        before = len(failures)
        blocked = {key for key, _ in failures}
        for key, rule in rules.items():
            if verdicts[key] is not True:
                continue
            deps = rule["prerequisites"] + [
                d["require"] for d in rule["conditional_dependencies"]
                if facts.get(d["when"]) is True]
            failures.update((key, dep) for dep in deps if dep in blocked)
        if len(failures) == before:
            return failures


def report(model, canonical, catalog, admission):
    rules = {r["expression"]: r for r in model["rules"]}
    if len(rules) != len(model["rules"]):
        raise ValueError("duplicate rules")
    evidence = set()
    for item in admission["evidence"]:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not item["id"]:
            raise ValueError("invalid evidence ID")
        identifier = item["id"]
        if identifier in evidence:
            raise ValueError("duplicate evidence ID")
        evidence.add(identifier)
    component_ids = set()
    for component in catalog["components"]:
        if (not isinstance(component, dict) or not isinstance(component.get("id"), str)
                or not component["id"]):
            raise ValueError("invalid component ID")
        identifier = component["id"]
        if identifier in component_ids:
            raise ValueError("duplicate component ID")
        component_ids.add(identifier)
    facts = {}
    allowed = {key for r in rules.values() for key in r["inputs"] + r["conditional_facts"]}
    allowed |= {d["when"] for r in rules.values() for d in r["conditional_dependencies"]}
    for item in admission["selection"]["facts"]:
        if not isinstance(item, dict):
            raise ValueError("invalid candidate fact record")
        key = item.get("key")
        references = item.get("evidence")
        if (not isinstance(key, str) or not key or key not in allowed
                or key == "approved_requirement_scope_assignment" or key in facts
                or type(item.get("value")) is not bool
                or not isinstance(references, list) or not references
                or any(not isinstance(ref, str) or not ref for ref in references)
                or len(references) != len(set(references))
                or not set(references) <= evidence
                or not isinstance(item.get("scope"), str) or not item["scope"].strip()):
            raise ValueError("invalid or unproven candidate fact: " + repr(key))
        facts[key] = item["value"]
    raw = {key: evaluate(rule, facts) for key, rule in rules.items()}
    issues = blockers(rules, facts)
    blocked = {key for key, _ in issues}
    primary = {}
    for component in catalog["components"]:
        for rid in component["requirements"]:
            if not isinstance(rid, str) or not rid or rid in primary:
                raise ValueError("invalid or duplicate primary allocation")
            primary[rid] = component["id"]
    review = {}
    for c in catalog["components"]:
        for item in c["design_review"]:
            if (not isinstance(item, dict) or not isinstance(item.get("requirement"), str)
                    or not item["requirement"]):
                raise ValueError("invalid requirement design")
            rid = item["requirement"]
            if rid in review:
                raise ValueError("duplicate requirement design")
            review[rid] = (c["id"], item)
    ids = {r["ID"] for r in canonical}
    if len(ids) != len(canonical) or ids != set(review) or ids != set(primary):
        raise ValueError("requirement allocation mismatch")
    if any(review[rid][0] != primary[rid] for rid in ids):
        raise ValueError("requirement allocation mismatch")
    if set(rules) != {r["Profiles"] for r in canonical}:
        raise ValueError("selection dictionary mismatch")
    portfolio = set(model["portfolio_nonwaivable"])
    if not portfolio <= ids:
        raise ValueError("unknown portfolio obligation")
    rows = []
    for z in canonical:
        rid, expr = z["ID"], z["Profiles"]
        component, design = review[rid]
        value = raw[expr]
        if rid in portfolio:
            disposition = "PORTFOLIO_RETAINED"
        elif expr == "ALL":
            disposition = "MANDATORY_SCOPE_UNRESOLVED"
        elif expr in blocked:
            disposition = "CANDIDATE_BLOCKED"
        elif value is True:
            disposition = "CANDIDATE_SELECTED_REVIEW"
        elif value is False:
            disposition = "CANDIDATE_NOT_SELECTED_REVIEW"
        else:
            disposition = "UNRESOLVED"
        rows.append({"requirement": rid, "component": component,
                     "expression": expr, "candidate_value": value,
                     "scope_proposal": design["scope_proposal"],
                     "disposition": disposition, "verification_id": z["Verification_ID"],
                     "acceptance": "NOT RUN", "applicability_approval": "OPEN"})
    return {"baseline": model["baseline"], "status": "NOT_ADMITTED",
            "source_review_commit": admission["source_review_commit"],
            "expression_results": raw, "dependency_blockers": sorted(issues),
            "requirements": rows}


def load():
    def read(name):
        return load_json(REAL / name)
    with (ROOT / "docs/architecture/12-Requirements-Verification.csv").open(
            encoding="utf-8", newline="") as f:
        canonical = list(csv.DictReader(f))
    return read("selection-model.json"), canonical, read("component-catalog.json"), read("companion-admission.json")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path)
    a = p.parse_args()
    result = report(*load())
    if a.out:
        atomic_write(a.out, dumps(result, indent=2) + "\n")
    counts = {}
    for r in result["requirements"]:
        counts[r["disposition"]] = counts.get(r["disposition"], 0) + 1
    print(dumps({"status": result["status"], "requirements": len(result["requirements"]),
                 "expressions": len(result["expression_results"]), "dispositions": counts}, sort_keys=True))


if __name__ == "__main__":
    main()
