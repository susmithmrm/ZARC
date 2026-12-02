"""Read-only normalized semantic mapping fixture, not a bus/protocol adapter."""
from fractions import Fraction
import re

from evidence_io import loads
from resource_headroom import digest
from verification_categories import exact, require, text

PROFILE = "ZARC_NORMALIZED_SEMANTIC_CATALOG_V1"
MAX_FIELDS = 4096
MAX_BYTES = 2 * 1024 * 1024


def identity(value):
    return text(value) and value == value.strip()


def sha(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def rational(row, label):
    exact(row, ("numerator", "denominator"), label)
    require(type(row["numerator"]) is int and -(1 << 31) <= row["numerator"] < (1 << 31)
            and type(row["denominator"]) is int and 0 < row["denominator"] < (1 << 31),
            "invalid rational " + label)
    return Fraction(row["numerator"], row["denominator"])


def scalar(value, kind):
    if kind == "BOOL":
        return type(value) is bool
    return type(value) is int and -(1 << 31) <= value < (1 << 31)


def catalog(raw, declared_version):
    doc = loads(raw.decode("utf-8"))
    exact(doc, ("schema", "profile", "version", "fields"), "catalog")
    require(type(doc["schema"]) is int and doc["schema"] == 1
            and doc["profile"] == PROFILE and doc["version"] == declared_version,
            "catalog identity mismatch")
    require(isinstance(doc["fields"], list) and 0 < len(doc["fields"]) <= MAX_FIELDS,
            "invalid field inventory")
    result = {}
    for row in doc["fields"]:
        exact(row, ("id", "kind", "type", "unit", "scale", "offset", "direction",
                    "quality", "authority", "initial", "invalid"), "catalog field")
        require(identity(row["id"]) and row["id"] not in result, "duplicate/invalid field ID")
        require(row["kind"] in ("SIGNAL", "EVENT", "DIAGNOSTIC")
                and row["type"] in ("INT32", "BOOL"), "unsupported kind/type")
        require(identity(row["unit"]) and row["direction"] in ("SOURCE_TO_SINK", "SINK_TO_SOURCE")
                and row["quality"] == "VALIDITY_EXPLICIT" and row["authority"] == "OBSERVATION_ONLY",
                "unsupported direction, quality or authority")
        scale = rational(row["scale"], "scale")
        offset = rational(row["offset"], "offset")
        require(scale != 0 and (row["type"] != "BOOL" or (scale == 1 and offset == 0)),
                "unsupported scale")
        require(scalar(row["initial"], row["type"]) and
                (row["invalid"] is None or scalar(row["invalid"], row["type"])),
                "invalid initial/invalid encoding")
        require(row["invalid"] is None or row["initial"] != row["invalid"],
                "initial and invalid encodings conflict")
        result[row["id"]] = dict(row, scale=scale, offset=offset)
    return result


def semantic_diff(a, b):
    return [key for key in ("kind", "type", "unit", "scale", "offset", "direction",
                            "quality", "authority", "initial", "invalid") if a[key] != b[key]]


def audit(plan, source_raw, target_raw):
    exact(plan, ("schema", "status", "profile", "source_version", "target_version",
                 "source_sha256", "target_sha256", "format_ref", "rights_ref",
                 "limitations", "mappings"), "mapping plan")
    require(type(plan["schema"]) is int and plan["schema"] == 1
            and plan["status"] == "CANDIDATE_NOT_ACCEPTED" and plan["profile"] == PROFILE,
            "unsupported mapping plan")
    require(all(identity(plan[k]) for k in ("source_version", "target_version",
                                             "format_ref", "rights_ref")),
            "missing format identity or declared rights")
    require(isinstance(plan["limitations"], list) and 0 < len(plan["limitations"]) <= 64
            and all(identity(x) for x in plan["limitations"]), "missing limitations")
    for key, raw in (("source_sha256", source_raw), ("target_sha256", target_raw)):
        require(isinstance(raw, bytes) and 0 < len(raw) <= MAX_BYTES
                and sha(plan[key]) and digest(raw) == plan[key], "catalog digest mismatch")
    source = catalog(source_raw, plan["source_version"])
    target = catalog(target_raw, plan["target_version"])
    require(isinstance(plan["mappings"], list) and len(plan["mappings"]) <= len(source),
            "invalid mapping inventory")
    by_source, used_target = {}, set()
    for row in plan["mappings"]:
        exact(row, ("source", "target", "disposition", "rationale"), "mapping")
        sid, tid = row["source"], row["target"]
        require(identity(sid) and sid in source and sid not in by_source,
                "unknown or duplicate source mapping")
        require(identity(row["rationale"]), "missing mapping rationale")
        if row["disposition"] == "MAP":
            require(identity(tid) and tid in target and tid not in used_target,
                    "unknown or ambiguous target mapping")
            used_target.add(tid)
        elif row["disposition"] == "UNSUPPORTED":
            require(tid is None, "unsupported field must not map")
        else:
            raise ValueError("unsupported mapping disposition")
        by_source[sid] = row
    mappings, findings = [], []
    for sid, spec in sorted(source.items()):
        row = by_source.get(sid)
        if row is None or row["disposition"] == "UNSUPPORTED":
            state = "UNMAPPED" if row is None else "UNSUPPORTED"
            mappings.append({"source": sid, "target": None, "state": state,
                             "rationale": None if row is None else row["rationale"]})
            findings.append({"source": sid, "reason": state})
            continue
        tid = row["target"]
        differences = semantic_diff(spec, target[tid])
        mappings.append({"source": sid, "target": tid,
                         "state": "INCOMPATIBLE" if differences else "EQUIVALENT_DECLARED",
                         "differing_fields": differences, "rationale": row["rationale"]})
        if differences:
            findings.append({"source": sid, "reason": "INCOMPATIBLE", "fields": differences})
    missing_targets = sorted(set(target) - used_target)
    for tid in missing_targets:
        findings.append({"target": tid, "reason": "UNMAPPED_TARGET"})
    return {"schema": 1, "profile": PROFILE, "status": "SEMANTIC_MAPPING_NOT_ACCEPTED",
            "source_version": plan["source_version"], "target_version": plan["target_version"],
            "source_sha256": plan["source_sha256"], "target_sha256": plan["target_sha256"],
            "format_ref": plan["format_ref"], "rights_ref": plan["rights_ref"],
            "limitations": plan["limitations"], "mappings": mappings,
            "unmapped_target_fields": missing_targets, "open_findings": findings,
            "declared_catalog_equivalent": not findings, "unattended_admission": False,
            "runtime_write_performed": False, "format_conformance_asserted": False,
            "rights_verified": False, "independent_peer_verified": False, "approval_asserted": False}
