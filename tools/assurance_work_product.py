"""Offline assurance work-product and change-impact review preparation.

Caller declarations are not approved applicability, actual verification, or
an independent assessment. Do not place confidential work products in public CI.
"""
import re

from evidence_io import loads
from resource_headroom import digest
from verification_categories import exact, require, text, index_baseline

DOMAINS = ("SOFTWARE", "HARDWARE", "TIMING", "INDEPENDENCE")
LIFECYCLE = ("SCOPE", "DESIGN", "IMPLEMENTATION", "VERIFICATION", "RELEASE", "MAINTENANCE")
MAX_BYTES = 2 * 1024 * 1024
MAX_ITEMS = 512


def identity(value):
    return text(value) and value == value.strip()


def sha(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def revision(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{40}", value) is not None


def snapshot(raw, expected, label):
    require(isinstance(raw, bytes) and 0 < len(raw) <= MAX_BYTES
            and sha(expected) and digest(raw) == expected, label + ": snapshot mismatch")
    return raw


def unique_ids(values, allowed, label):
    require(isinstance(values, list) and 0 < len(values) <= MAX_ITEMS
            and all(identity(x) and x in allowed for x in values)
            and len(set(values)) == len(values), label + ": invalid membership")
    return set(values)


def audit(plan, baseline_raw, before_raw, after_raw, evidence_raw):
    exact(plan, ("schema", "status", "product", "configuration", "base", "head",
                 "baseline_sha256", "before_sha256", "after_sha256", "evidence_sha256",
                 "scope_ref", "work_products"), "assurance plan")
    require(type(plan["schema"]) is int and plan["schema"] == 1
            and plan["status"] == "CANDIDATE_NOT_ACCEPTED", "unsupported scope")
    require(all(identity(plan[k]) for k in ("product", "configuration", "scope_ref"))
            and revision(plan["base"]) and revision(plan["head"])
            and plan["base"] != plan["head"], "invalid comparison identity")
    baseline = index_baseline(snapshot(baseline_raw, plan["baseline_sha256"], "baseline"))
    def read(raw, key):
        return loads(snapshot(raw, plan[key], key).decode("utf-8"))

    def inputs(raw, key, commit):
        record = read(raw, key)
        exact(record, ("schema", "product", "configuration", "revision", "domains"), "input record")
        require(type(record["schema"]) is int and record["schema"] == 1
                and record["revision"] == commit
                and all(record[k] == plan[k] for k in ("product", "configuration")),
                "input identity mismatch")
        exact(record["domains"], DOMAINS, "impact domains")
        for value in record["domains"].values():
            require(value is None or sha(value), "invalid domain digest")
        return record["domains"]

    before = inputs(before_raw, "before_sha256", plan["base"])
    after = inputs(after_raw, "after_sha256", plan["head"])
    changes = {domain: ("UNRESOLVED" if before[domain] is None or after[domain] is None else
                        "CHANGED" if before[domain] != after[domain] else "UNCHANGED_DECLARED")
               for domain in DOMAINS}
    require(isinstance(plan["work_products"], list)
            and 0 < len(plan["work_products"]) <= MAX_ITEMS, "invalid work-product inventory")
    products, coverage = {}, set()
    for row in plan["work_products"]:
        exact(row, ("id", "requirements", "stage", "owner_role", "inputs",
                    "independent_review_required", "acceptance_ref"), "work product")
        wid = row["id"]
        require(identity(wid) and wid not in products and identity(row["owner_role"])
                and identity(row["acceptance_ref"]) and row["stage"] in LIFECYCLE,
                "invalid work-product identity")
        require(type(row["independent_review_required"]) is bool, "invalid review allocation")
        unique_ids(row["requirements"], baseline, "requirement allocation")
        domains = unique_ids(row["inputs"], DOMAINS, "domain allocation")
        if "INDEPENDENCE" in domains:
            require(row["independent_review_required"], "independence input requires independent review")
        coverage.update(domains)
        products[wid] = row
    require(coverage == set(DOMAINS), "incomplete impact domain coverage")

    evidence = read(evidence_raw, "evidence_sha256")
    exact(evidence, ("schema", "product", "configuration", "revision", "records"), "evidence")
    require(type(evidence["schema"]) is int and evidence["schema"] == 1
            and evidence["revision"] == plan["head"]
            and all(evidence[k] == plan[k] for k in ("product", "configuration")),
            "evidence identity mismatch")
    require(isinstance(evidence["records"], list) and len(evidence["records"]) <= len(products),
            "invalid evidence inventory")
    supplied = {}
    for row in evidence["records"]:
        exact(row, ("id", "revision", "work_product_sha256", "author_ref", "reviewer_ref",
                    "review_ref", "verification_ref", "status"), "work-product evidence")
        wid = row["id"]
        require(identity(wid) and wid in products and wid not in supplied
                and row["revision"] in (plan["base"], plan["head"]), "unexpected evidence identity")
        require(row["status"] in ("DECLARED", "UNAVAILABLE"), "unsupported evidence verdict")
        keys = ("work_product_sha256", "author_ref", "reviewer_ref", "review_ref", "verification_ref")
        if row["status"] == "UNAVAILABLE":
            require(all(row[k] is None for k in keys), "unavailable record asserts evidence")
        else:
            require(sha(row["work_product_sha256"]) and identity(row["author_ref"])
                    and all(row[k] is None or identity(row[k]) for k in keys[2:]),
                    "invalid evidence reference")
        supplied[wid] = row

    findings, records = [], []
    impacted_requirements = set()
    for wid, spec in sorted(products.items()):
        changed = [domain for domain in spec["inputs"] if changes[domain] != "UNCHANGED_DECLARED"]
        item = supplied.get(wid)
        reasons = []
        if changed:
            impacted_requirements.update(spec["requirements"])
            reasons.append("REVERIFICATION_REQUIRED")
        if item is None or item["status"] == "UNAVAILABLE":
            reasons.append("WORK_PRODUCT_UNAVAILABLE")
        else:
            if item["revision"] != plan["head"]:
                reasons.append("STALE_REVISION")
            if item["reviewer_ref"] is None or item["review_ref"] is None:
                reasons.append("REVIEW_REFERENCE_MISSING")
            if spec["independent_review_required"] and (
                    item["reviewer_ref"] is None or item["author_ref"] == item["reviewer_ref"]):
                reasons.append("INDEPENDENCE_UNRESOLVED")
            if item["verification_ref"] is None:
                reasons.append("VERIFICATION_REFERENCE_MISSING")
        findings.extend({"work_product": wid, "reason": reason} for reason in reasons)
        records.append({"id": wid, "requirements": spec["requirements"], "stage": spec["stage"],
                        "owner_role": spec["owner_role"], "changed_or_unresolved_inputs": changed,
                        "independent_review_required": spec["independent_review_required"],
                        "evidence_revision": None if item is None else item["revision"],
                        "findings": reasons, "acceptance_asserted": False})
    return {"schema": 1, "status": "ASSURANCE_WORK_PRODUCT_REVIEW_NOT_ACCEPTED",
            "product": plan["product"], "configuration": plan["configuration"],
            "base": plan["base"], "head": plan["head"],
            "domain_changes": changes, "impacted_requirements": sorted(impacted_requirements),
            "records": records, "open_findings": findings,
            "release_blocked": True, "release_authorized": False,
            "actual_change_verified": False, "independence_verified": False,
            "standards_conformance_asserted": False, "approval_asserted": False}
