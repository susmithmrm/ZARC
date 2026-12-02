"""Offline comparison of pre/post benign maintenance observations.

This fixture never accesses a diagnostic service, changes configuration, or
executes a maintenance action. All evidence is supplied by the caller.
"""
import re
from evidence_io import loads
from resource_headroom import digest, uint
from verification_categories import exact, require, text

MAX_RECORDS = 4096
MAX_BYTES = 2 * 1024 * 1024


def label(value):
    return text(value) and value == value.strip()


def sha(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def collection(value, name):
    require(isinstance(value, list) and len(value) <= MAX_RECORDS, "invalid " + name)
    return value


def audit(plan, before_raw, after_raw):
    exact(plan, ("schema", "status", "revision", "configuration", "catalog_version",
                 "client_profile", "event_ref", "before_sha256", "after_sha256",
                 "inventory", "expected_after", "limitations"), "plan")
    require(type(plan["schema"]) is int and plan["schema"] == 1
            and plan["status"] == "CANDIDATE_NOT_ACCEPTED"
            and isinstance(plan["revision"], str)
            and re.fullmatch(r"[0-9a-f]{40}", plan["revision"])
            and all(label(plan[k]) for k in ("configuration","catalog_version","client_profile","event_ref")),
            "invalid plan identity")
    require(isinstance(plan["limitations"], list) and 0 < len(plan["limitations"]) <= 64
            and all(label(x) for x in plan["limitations"]), "missing limitations")
    inventory = {}
    for row in collection(plan["inventory"], "inventory allocation"):
        exact(row, ("id","kind","unit"), "allocated record")
        require(label(row["id"]) and row["id"] not in inventory
                and row["kind"] in ("INVENTORY","DIAGNOSTIC")
                and label(row["unit"]), "invalid allocated record")
        inventory[row["id"]] = row
    require(bool(inventory), "empty allocation")
    expected = plan["expected_after"]
    require(isinstance(expected, dict) and set(expected) == set(inventory)
            and all(x in ("AVAILABLE","UNAVAILABLE") for x in expected.values()),
            "incomplete expected availability")
    findings = []

    def read(raw, key, phase):
        require(isinstance(raw, bytes) and 0 < len(raw) <= MAX_BYTES
                and sha(plan[key]) and digest(raw) == plan[key], "snapshot identity mismatch")
        doc = loads(raw.decode("utf-8"))
        exact(doc, ("schema","revision","configuration","catalog_version","client_profile",
                    "phase","event_ref","snapshot_seq","records","history"), "snapshot")
        require(type(doc["schema"]) is int and doc["schema"] == 1
                and doc["phase"] == phase
                and all(doc[k] == plan[k] for k in ("revision","configuration","catalog_version",
                                                   "client_profile","event_ref"))
                and uint(doc["snapshot_seq"]), "snapshot scope or identity mismatch")
        records = {}
        for row in collection(doc["records"], "snapshot records"):
            exact(row, ("id","kind","unit","availability","value_ref","observation_ref"), "record")
            rid = row["id"]
            require(label(rid) and rid in inventory and rid not in records
                    and all(row[k] == inventory[rid][k] for k in ("kind","unit"))
                    and row["availability"] in ("AVAILABLE","UNAVAILABLE"),
                    "record identity or semantics mismatch")
            if row["availability"] == "AVAILABLE":
                require(sha(row["value_ref"]) and label(row["observation_ref"]), "missing observation")
            else:
                require(row["value_ref"] is None and (row["observation_ref"] is None or label(row["observation_ref"])),
                        "unavailable record asserts value")
            records[rid] = row
        for rid in sorted(set(inventory) - set(records)):
            findings.append(dict(phase=phase, id=rid, reason="MISSING_DISCOVERY_RECORD"))
        history = {}
        prev = -1
        for row in collection(doc["history"], "history"):
            exact(row, ("seq","id","event","event_ref","observation_ref"), "history record")
            require(uint(row["seq"]) and prev < row["seq"] <= doc["snapshot_seq"]
                    and label(row["id"]) and row["id"] in inventory
                    and row["event"] in ("OBSERVATION","MAINTENANCE_RECORDED","UNAVAILABLE")
                    and label(row["event_ref"]) and label(row["observation_ref"]),
                    "history identity/order mismatch")
            prev = row["seq"]
            history[prev] = row
        return doc["snapshot_seq"], records, history

    bseq, before, bh = read(before_raw, "before_sha256", "BEFORE")
    aseq, after, ah = read(after_raw, "after_sha256", "AFTER")
    require(aseq > bseq, "snapshot sequence did not advance")
    for seq, row in bh.items():
        if ah.get(seq) != row:
            findings.append(dict(phase="AFTER", id=row["id"], reason="PRIOR_HISTORY_MISSING_OR_CHANGED", seq=seq))
    new_events = [row for seq,row in ah.items() if seq > bseq]
    if not any(row["event"] == "MAINTENANCE_RECORDED" and row["event_ref"] == plan["event_ref"]
               for row in new_events):
        findings.append(dict(phase="AFTER", id=None, reason="MAINTENANCE_PROVENANCE_MISSING"))
    for seq in sorted(set(ah) - set(bh)):
        if seq <= bseq:
            findings.append(dict(phase="AFTER", id=ah[seq]["id"], reason="BACKDATED_HISTORY", seq=seq))
    for rid,row in sorted(after.items()):
        if row["availability"] != expected[rid]:
            findings.append(dict(phase="AFTER", id=rid, reason="AVAILABILITY_MISMATCH"))
    return {"schema":1,"status":"MAINTENANCE_OBSERVATION_NOT_ACCEPTED",
            "revision":plan["revision"],"configuration":plan["configuration"],
            "catalog_version":plan["catalog_version"],"client_profile":plan["client_profile"],
            "before_sha256":plan["before_sha256"],"after_sha256":plan["after_sha256"],
            "before_discovered":sorted(before),"after_discovered":sorted(after),
            "before_history_count":len(bh),"after_history_count":len(ah),
            "open_findings":findings,"declared_observations_match":not findings,
            "actual_service_access_verified":False,"maintenance_execution_verified":False,
            "independent_client_verified":False,"protocol_conformance_asserted":False,
            "approval_asserted":False}
