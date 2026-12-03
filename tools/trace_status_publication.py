# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Project public trace and exact-scope verification-record statuses without granting approval."""
import argparse
import csv
import hashlib
import io
import json
import re
from pathlib import Path

TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,95}")
COMMIT = re.compile(r"[0-9a-f]{40}")
DIGEST = re.compile(r"[0-9a-f]{64}")
MAX_FILE = 2 * 1024 * 1024
MAX_REQUIREMENTS = 1024
MAX_CONFIGS = 32


def need(condition, message):
    if not condition:
        raise ValueError(message)


def matches(regex, value):
    return type(value) is str and regex.fullmatch(value) is not None


def fields(obj, *keys):
    return type(obj) is dict and obj.keys() == set(keys)


def unique_pairs(items):
    result = {}
    for key, value in items:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def read(path):
    with path.open("rb") as f:
        data = f.read(MAX_FILE + 1)
    need(0 < len(data) <= MAX_FILE, "invalid input size")
    return data


def table(data, *required):
    reader = csv.DictReader(io.StringIO(data.decode("utf-8"), newline=""), strict=True)
    names = reader.fieldnames or []
    need(len(names) == len(set(names)) and set(required) <= set(names), "invalid CSV header")
    rows = []
    for row in reader:
        need(None not in row and None not in row.values(), "incomplete CSV row")
        rows.append(row)
        need(len(rows) <= MAX_REQUIREMENTS, "too many requirement rows")
    return rows


def indexed(rows, key):
    result = {}
    for row in rows:
        identity = row[key]
        need(matches(TOKEN, identity) and identity not in result, "invalid or repeated identity")
        result[identity] = row
    return result


def project(commit, canonical, ledger, source=None):
    need(matches(COMMIT, commit), "expected checkout commit")
    requirements = indexed(table(canonical, "ID", "Verification_ID"), "ID")
    mappings = indexed(table(ledger, "Requirement_ID", "Verification_ID", "Mapping_status",
                             "Evidence", "Independent_review"), "Requirement_ID")
    need(requirements and requirements.keys() == mappings.keys(), "requirement inventory mismatch")
    indexed(list(requirements.values()), "Verification_ID")
    trace = []
    for key, rule in requirements.items():
        row = mappings[key]
        need(row["Verification_ID"] == rule["Verification_ID"], "verification identity mismatch")
        need(row["Mapping_status"] in ("UNMAPPED", "CANDIDATE_PARTIAL"), "unknown candidate mapping status")
        # A future baseline/acceptance transition requires an explicit contract update, not coercion.
        need(row["Evidence"] == "NOT RUN" and row["Independent_review"] == "OPEN",
             "unsupported candidate evidence or review state")
        trace.append({"requirement": key, "verification": rule["Verification_ID"],
                      "mapping": row["Mapping_status"], "candidate_evidence": "NOT RUN",
                      "candidate_review": "OPEN"})

    result = {"schema": 1, "source_commit": commit,
              "candidate_sha256": hashlib.sha256(canonical).hexdigest(),
              "mapping_sha256": hashlib.sha256(ledger).hexdigest(),
              "trace": trace, "configurations": [], "publication_status": "NO_CONFIGURATION_RECORDS",
              "authorization_verified": False}
    if source is None:
        return result

    data = json.loads(source.decode("utf-8"), object_pairs_hook=unique_pairs)
    need(fields(data, "schema", "source_commit", "publication", "configurations", "results") and
         type(data["schema"]) is int and data["schema"] == 1 and data["source_commit"] == commit and
         data["publication"] == "PUBLIC_METADATA_ONLY", "verification record revision or disclosure mismatch")
    configs, records = data["configurations"], data["results"]
    need(type(configs) is list and 0 < len(configs) <= MAX_CONFIGS, "configuration inventory")
    need(type(records) is list and len(records) <= len(configs) * len(requirements), "result inventory")
    by_config = {}
    for config in configs:
        need(fields(config, "id", "status", "support_ref"), "configuration fields")
        key, status, ref = config["id"], config["status"], config["support_ref"]
        need(matches(TOKEN, key) and key not in by_config, "configuration identity")
        need(status in ("UNASSESSED", "UNSUPPORTED", "SUPPORTED") and
             (ref is None if status == "UNASSESSED" else matches(TOKEN, ref)), "configuration status")
        by_config[key] = config

    by_result = {}
    for record in records:
        need(fields(record, "configuration", "requirement", "verification", "status",
                    "evidence_sha256", "review_ref"), "verification record fields")
        cfg, req = record["configuration"], record["requirement"]
        need(matches(TOKEN, cfg) and matches(TOKEN, req) and cfg in by_config and req in requirements,
             "verification scope")
        need(record["verification"] == requirements[req]["Verification_ID"] and
             (cfg, req) not in by_result, "verification identity")
        status, digest, ref = record["status"], record["evidence_sha256"], record["review_ref"]
        need(status in ("NOT_RUN", "BLOCKED", "FAILED", "PASSED", "RECORDED_ACCEPTED"),
             "verification record status")
        need((digest is None or matches(DIGEST, digest)) if status == "BLOCKED" else
             (digest is None if status == "NOT_RUN" else matches(DIGEST, digest)), "evidence digest")
        need((matches(TOKEN, ref) and by_config[cfg]["status"] == "SUPPORTED")
             if status == "RECORDED_ACCEPTED" else ref is None, "review or support record required")
        by_result[cfg, req] = record

    for cfg in sorted(by_config):
        entries = []
        for req, rule in requirements.items():
            entry = {"requirement": req, "verification": rule["Verification_ID"]}
            stored = by_result.get((cfg, req))
            if stored is None:
                entry.update(status="MISSING", evidence_sha256=None, review_ref=None)
            else:
                entry.update({k: stored[k] for k in ("status", "evidence_sha256", "review_ref")})
            entries.append(entry)
        result["configurations"].append({**by_config[cfg], "results": entries})
    result["publication_status"] = "CALLER_SUPPLIED_PUBLIC_METADATA"
    result["verification_metadata_sha256"] = hashlib.sha256(source).hexdigest()
    return result


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--commit", required=True, help="exact source checkout commit")
    p.add_argument("--canonical", type=Path, default=Path("docs/requirements-v2/Z12.csv"))
    p.add_argument("--ledger", type=Path, default=Path("requirements/CURRENT-IMPLEMENTATION.csv"))
    p.add_argument("--public-verification-metadata", type=Path)
    a = p.parse_args(argv)
    try:
        report = project(a.commit, read(a.canonical), read(a.ledger),
                         read(a.public_verification_metadata) if a.public_verification_metadata else None)
    except (OSError, ValueError, csv.Error) as e:
        p.exit(2, f"publication refused: {e}\n")
    print(json.dumps(report, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
