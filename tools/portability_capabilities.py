# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Gate required capabilities against the scoped thermal-reference inventory."""
import argparse
import json
from pathlib import Path, PurePosixPath
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
INVENTORY = ROOT / "examples/thermal/target-capabilities.json"
CAPABILITIES = ("REFERENCE_BUILD", "LOGICAL_REPLAY", "RECORDED_OBSERVATION",
                "PHYSICAL_EXECUTION", "PRODUCT_OPERATION")
STATUSES = ("reference_evidenced", "open", "not_provided")
CLAIM_LIMITS = {
    "NATIVE": frozenset({"REFERENCE_BUILD"}),
    "ISOLATED_INTEGRATION": frozenset({"REFERENCE_BUILD", "LOGICAL_REPLAY"}),
    "EXTERNAL_INTEROPERABILITY": frozenset({"RECORDED_OBSERVATION"}),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate key: {key}")
        result[key] = value
    return result


def checked_list(rows, choices, context):
    require(isinstance(rows, list) and all(isinstance(s, str) and s in choices for s in rows),
            f"{context}: unknown or malformed capability")
    require(len(set(rows)) == len(rows), f"{context}: repeated capability")
    return set(rows)


def trace_exists(value, root):
    if not isinstance(value, str):
        return False
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or path.as_posix() != value:
        return False
    if not (value.startswith(".github/workflows/") or value.startswith("docs/")):
        return False
    source = (root / value).resolve()
    return source.is_relative_to(root.resolve()) and source.is_file()


def inventory(data, root=ROOT):
    require(isinstance(data, dict) and set(data) == {"schema", "profile", "targets"}
            and type(data["schema"]) is int and data["schema"] == 1
            and data["profile"] == "thermal-reference", "inventory identity")
    rows = data["targets"]
    require(isinstance(rows, list) and 0 < len(rows) <= 64, "target inventory bounds")
    result = {}
    for row in rows:
        require(isinstance(row, dict) and set(row) == {"id", "integration", "limits", "trace", *STATUSES},
                "target fields")
        key, kind = row["id"], row["integration"]
        require(isinstance(key, str) and re.fullmatch(r"[a-z0-9_]{1,48}", key)
                and key not in result, "invalid or repeated target id")
        require(isinstance(kind, str) and kind in CLAIM_LIMITS, f"{key}: unknown integration kind")
        statuses = {}
        for status in STATUSES:
            values = checked_list(row[status], CAPABILITIES, key)
            require(not (statuses.keys() & values), f"{key}: contradictory capability")
            statuses.update((cap, status.upper()) for cap in values)
        require(statuses.keys() == set(CAPABILITIES), f"{key}: unclassified capability")
        require(set(row["reference_evidenced"]) <= CLAIM_LIMITS[kind],
                f"{key}: capability outside classified reference scope")
        require(isinstance(row["limits"], str) and 0 < len(row["limits"].strip()) <= 500,
                f"{key}: explicit limits required")
        trace = row["trace"]
        require(isinstance(trace, list) and all(trace_exists(path, root) for path in trace)
                and len(set(trace)) == len(trace), f"{key}: invalid or missing trace path")
        if row["reference_evidenced"]:
            require(any(path.startswith(".github/workflows/") for path in trace)
                    and any(path.startswith("docs/") for path in trace),
                    f"{key}: candidate claims need workflow and scope traces")
        result[key] = {"integration": kind, "limits": row["limits"],
                       "capabilities": statuses, "trace": sorted(trace)}
    return result


def gate(targets, target, required):
    require(target in targets, "unknown target; no reference support is declared")
    requested = checked_list(required, CAPABILITIES, "required")
    require(bool(requested), "at least one capability must be required")
    record = targets[target]
    blocked = {cap: record["capabilities"][cap] for cap in sorted(requested)
               if record["capabilities"][cap] != "REFERENCE_EVIDENCED"}
    return {"target": target, **record, "required": sorted(requested), "blocked": blocked,
            "result": "REFUSED" if blocked else "REFERENCE_SCOPE_MATCH",
            "product_admission": "NOT GRANTED"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target")
    parser.add_argument("--require", action="append", choices=CAPABILITIES)
    args = parser.parse_args()
    if bool(args.target) != bool(args.require):
        parser.error("--target and --require must be specified together")
    try:
        with INVENTORY.open("rb") as source:
            content = source.read(64 * 1024 + 1)
        require(0 < len(content) <= 64 * 1024, "inventory byte bounds")
        targets = inventory(json.loads(content, object_pairs_hook=unique))
        report = {"targets": targets, "product_admission": "NOT GRANTED"}
        if args.target:
            report = gate(targets, args.target, args.require)
    except (OSError, ValueError) as error:
        print(f"target capability input refused: {error}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, sort_keys=True))
    return 1 if report.get("blocked") else 0


if __name__ == "__main__":
    sys.exit(main())
