"""Candidate market applicability and vehicle evidence inventory; no legal determination."""
import re

from evidence_io import loads
from resource_headroom import digest
from verification_categories import exact, require, text, index_baseline

TOPICS = ("SAFETY", "CYBERSECURITY", "SOFTWARE_LIFECYCLE", "AI_DATA",
          "VEHICLE_UPDATE", "OTHER")
STAGES = ("intended", "configured", "built", "deployed", "observed")
ROLES = ("PLATFORM", "SUPPLIER", "SYSTEM_APPROVAL_HOLDER")
MAX_ITEMS = 512
MAX_BYTES = 2 * 1024 * 1024


def identity(value):
    return text(value) and value == value.strip()


def sha(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def snapshot(raw, expected):
    require(isinstance(raw, bytes) and 0 < len(raw) <= MAX_BYTES
            and sha(expected) and digest(raw) == expected, "snapshot identity mismatch")
    return raw


def membership(values, allowed, label):
    require(isinstance(values, list) and 0 < len(values) <= MAX_ITEMS
            and all(identity(x) and x in allowed for x in values)
            and len(set(values)) == len(values), label + ": invalid membership")
    return set(values)


def audit(plan, baseline_raw, evidence_raw):
    exact(plan, ("schema", "status", "product", "configuration", "revision",
                 "baseline_sha256", "evidence_sha256", "markets", "obligations"),
          "applicability plan")
    require(type(plan["schema"]) is int and plan["schema"] == 1
            and plan["status"] == "CANDIDATE_NOT_ACCEPTED", "unsupported plan status")
    require(all(identity(plan[k]) for k in ("product", "configuration"))
            and isinstance(plan["revision"], str)
            and re.fullmatch(r"[0-9a-f]{40}", plan["revision"]), "invalid product identity")
    baseline = index_baseline(snapshot(baseline_raw, plan["baseline_sha256"]))
    require(isinstance(plan["markets"], list) and 0 < len(plan["markets"]) <= 64,
            "invalid market inventory")
    markets, scopes = {}, set()
    for row in plan["markets"]:
        exact(row, ("id", "jurisdiction", "sector", "vehicle_scope", "scope_ref"), "market")
        mid = row["id"]
        require(all(identity(row[k]) for k in ("id", "jurisdiction", "sector", "scope_ref"))
                and mid not in markets, "duplicate/invalid market")
        scope = (row["jurisdiction"], row["sector"])
        require(scope not in scopes, "duplicate jurisdiction/sector")
        scopes.add(scope)
        require(row["vehicle_scope"] in ("SELECTED", "UNRESOLVED", "PROPOSED_NOT_APPLICABLE"),
                "unsupported vehicle scope")
        markets[mid] = row
    require(isinstance(plan["obligations"], list) and len(plan["obligations"]) <= MAX_ITEMS,
            "invalid obligation inventory")
    obligations, covered = {}, set()
    for row in plan["obligations"]:
        exact(row, ("id", "market", "topic", "reference", "edition", "requirements",
                    "owner_role", "applicability", "rationale", "required_evidence"), "obligation")
        oid = row["id"]
        require(all(identity(row[k]) for k in ("id", "market", "reference", "edition", "rationale"))
                and oid not in obligations and row["market"] in markets, "invalid obligation identity")
        require(row["topic"] in TOPICS and row["owner_role"] in ROLES, "invalid topic or responsibility")
        require(row["applicability"] in ("OPEN", "PROPOSED_APPLICABLE", "PROPOSED_NOT_APPLICABLE"),
                "unsupported applicability decision")
        membership(row["requirements"], baseline, "canonical requirements")
        require(isinstance(row["required_evidence"], list)
                and len(row["required_evidence"]) <= 64
                and all(identity(x) for x in row["required_evidence"])
                and len(set(row["required_evidence"])) == len(row["required_evidence"]),
                "invalid evidence inventory")
        if row["applicability"] == "PROPOSED_APPLICABLE":
            require(bool(row["required_evidence"]), "applicable proposal lacks evidence allocation")
        if (row["topic"] == "VEHICLE_UPDATE" and
                markets[row["market"]]["vehicle_scope"] == "SELECTED"):
            require("ZARC-ADOPT-027" in row["requirements"], "missing vehicle update trace")
        obligations[oid] = row
        covered.add((row["market"], row["topic"]))
    doc = loads(snapshot(evidence_raw, plan["evidence_sha256"]).decode("utf-8"))
    exact(doc, ("schema", "product", "configuration", "revision", "records"), "evidence")
    require(type(doc["schema"]) is int and doc["schema"] == 1
            and all(doc[k] == plan[k] for k in ("product", "configuration", "revision")),
            "evidence identity mismatch")
    require(isinstance(doc["records"], list) and len(doc["records"]) <= len(obligations),
            "invalid evidence records")
    records = {}
    for row in doc["records"]:
        exact(row, ("obligation", "market", "reviewer_ref", "review_ref", "evidence",
                    "configuration_stages", "status"), "obligation evidence")
        oid = row["obligation"]
        require(identity(oid) and oid in obligations and oid not in records
                and row["market"] == obligations[oid]["market"], "invalid evidence allocation")
        require(row["status"] in ("DECLARED", "UNAVAILABLE"), "unsupported evidence disposition")
        require(all(row[k] is None or identity(row[k]) for k in ("reviewer_ref", "review_ref")),
                "invalid reviewer reference")
        exact(row["configuration_stages"], STAGES, "configuration stages")
        require(all(v is None or sha(v) for v in row["configuration_stages"].values()),
                "invalid configuration stage digest")
        refs = row["evidence"]
        require(isinstance(refs, dict) and set(refs) <= set(obligations[oid]["required_evidence"])
                and all(sha(v) for v in refs.values()), "unallocated or invalid evidence digest")
        if row["status"] == "UNAVAILABLE":
            require(not refs and all(v is None for v in row["configuration_stages"].values())
                    and row["reviewer_ref"] is None and row["review_ref"] is None,
                    "unavailable record asserts evidence")
        records[oid] = row
    findings, output = [], []
    for mid in sorted(markets):
        for topic in TOPICS:
            if (mid, topic) not in covered:
                findings.append({"market": mid, "topic": topic, "reason": "TOPIC_UNALLOCATED"})
    for oid, row in sorted(obligations.items()):
        rec = records.get(oid)
        reasons = []
        if row["applicability"] != "PROPOSED_APPLICABLE":
            reasons.append("APPLICABILITY_REVIEW_REQUIRED")
        if rec is None or rec["status"] == "UNAVAILABLE":
            reasons.append("EVIDENCE_UNAVAILABLE")
        else:
            if rec["reviewer_ref"] is None or rec["review_ref"] is None:
                reasons.append("REVIEW_REFERENCE_MISSING")
            for key in sorted(set(row["required_evidence"]) - set(rec["evidence"])):
                reasons.append("MISSING_EVIDENCE:" + key)
            if (row["topic"] == "VEHICLE_UPDATE" and
                    markets[row["market"]]["vehicle_scope"] == "SELECTED"):
                for stage in STAGES:
                    if rec["configuration_stages"][stage] is None:
                        reasons.append("MISSING_CONFIGURATION_STAGE:" + stage)
        findings.extend({"market": row["market"], "obligation": oid, "reason": reason}
                        for reason in reasons)
        output.append({"obligation": oid, "market": row["market"], "topic": row["topic"],
                       "reference": row["reference"], "edition": row["edition"],
                       "requirements": row["requirements"], "owner_role": row["owner_role"],
                       "applicability": row["applicability"], "rationale": row["rationale"],
                       "findings": reasons, "acceptance_asserted": False})
    return {"schema": 1, "status": "MARKET_APPLICABILITY_REVIEW_NOT_ACCEPTED",
            "product": plan["product"], "configuration": plan["configuration"],
            "revision": plan["revision"], "markets": [markets[k] for k in sorted(markets)],
            "obligations": output, "open_findings": findings,
            "legal_applicability_verified": False, "reviewer_qualification_verified": False,
            "configuration_identity_verified": False, "release_authorized": False,
            "type_approval_asserted": False, "standards_conformance_asserted": False,
            "approval_asserted": False}
