# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Project exact historical build-only evidence into a candidate public target matrix."""
import argparse
import hashlib
import json
from pathlib import Path
import re

HEX = re.compile(r"[a-f0-9]{64}\Z")
REV = re.compile(r"[a-f0-9]{40}\Z")
BOARD = re.compile(r"[a-z0-9_]{2,40}\Z")
SNAPSHOT = {"schema", "release_state", "source_commit", "workflow_run",
            "reconciled_archive_id", "reconciled_archive_sha256", "records"}
RECORD = {"archive_id", "archive_sha256", "board", "config_sha256", "elf_sha256",
          "hardware_revision", "measurement_scope", "profile", "source_commit", "toolchain",
          "toolchain_record_sha256", "zephyr_commit"}
SCOPE = "HISTORICAL_CANDIDATE_EVIDENCE"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def pattern(value, regex):
    return type(value) is str and regex.fullmatch(value) is not None


def fields(obj, keys):
    return type(obj) is dict and obj.keys() == keys


def positive(value):
    return type(value) is int and value > 0


def parse_pairs(pairs):
    out = {}
    for key, value in pairs:
        require(key not in out, "duplicate JSON field")
        out[key] = value
    return out


def project(raw, requested_revision):
    require(type(raw) is bytes and 0 < len(raw) <= 32768, "snapshot size")
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=parse_pairs)
    require(fields(data, SNAPSHOT) and type(data["schema"]) is int and data["schema"] == 1
            and data["release_state"] == SCOPE, "only historical build-only scope supported")
    require(pattern(requested_revision, REV) and data["source_commit"] == requested_revision,
            "requested scope does not match exact evidence checkout")
    require(positive(data["workflow_run"]) and positive(data["reconciled_archive_id"])
            and pattern(data["reconciled_archive_sha256"], HEX), "evidence run or archive identity")
    records = data["records"]
    require(type(records) is list and 0 < len(records) <= 16, "target records unavailable")
    run = f"https://github.com/zarc-labs/ZARC/actions/runs/{data['workflow_run']}"
    claimed = set()
    rows = []
    for r in records:
        require(fields(r, RECORD), "unknown record fields or unsupported promotion")
        require(r["source_commit"] == requested_revision and pattern(r["zephyr_commit"], REV)
                and pattern(r["board"], BOARD) and r["hardware_revision"] is None
                and r["measurement_scope"] == "BUILD_ONLY"
                and r["profile"] == "zephyr-reference-replay"
                and r["toolchain"] == "arm-zephyr-eabi-gcc (Zephyr SDK 0.17.2) 12.2.0",
                "unsupported or mismatched target scope")
        require(positive(r["archive_id"]) and r["archive_id"] != data["reconciled_archive_id"]
                and all(pattern(r[k], HEX) for k in ("archive_sha256", "config_sha256", "elf_sha256",
                                                      "toolchain_record_sha256")), "target evidence identity")
        for key in ("board", "archive_id", "archive_sha256", "elf_sha256"):
            pair = (key, r[key])
            require(pair not in claimed, "duplicate or wrongly reused target evidence")
            claimed.add(pair)
        rows.append({
            "configuration": {k: r[k] for k in ("board", "hardware_revision", "profile",
                                                 "source_commit", "toolchain", "config_sha256",
                                                 "elf_sha256", "toolchain_record_sha256")},
            "os": {"id": "Zephyr", "commit": r["zephyr_commit"]},
            "transport": "NOT_EVALUATED",
            "capabilities": {
                "cross_compile_reference": "BUILD_ONLY",
                "software_execution_on_exact_device": "NOT_RUN",
                "simulation_on_exact_configuration": "NOT_RUN",
                "physical_validation": "NOT_RUN",
                "independent_qualification": "OPEN",
                "production_support": "UNSUPPORTED_IN_THIS_CANDIDATE_SCOPE",
            },
            "evidence": {"archive": f"{run}/artifacts/{r['archive_id']}",
                         "archive_sha256": r["archive_sha256"]},
            "gaps": ["physical board revision unknown", "physical execution and transport not evaluated",
                     "no independent qualification or release approval"],
        })
    return {"schema": 1, "scope": SCOPE, "evidence_commit": requested_revision, "release_approved": False,
            "input_sha256": hashlib.sha256(raw).hexdigest(),
            "evidence_workflow": run,
            "reconciliation_archive": f"{run}/artifacts/{data['reconciled_archive_id']}",
            "reconciliation_archive_sha256": data["reconciled_archive_sha256"],
            "records": sorted(rows, key=lambda a: a["configuration"]["board"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--evidence-revision", required=True)
    args = parser.parse_args()
    try:
        with args.snapshot.open("rb") as stream:
            raw = stream.read(32769)
        print(json.dumps(project(raw, args.evidence_revision), indent=2, sort_keys=True))
    except (ValueError, OSError, RecursionError) as error:
        parser.exit(2, str(error) + "\n")


if __name__ == "__main__":
    main()
