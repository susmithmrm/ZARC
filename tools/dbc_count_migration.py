# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Offline migration of one explicitly supported synthetic DBC count signal."""
import argparse
import hashlib
import json
from pathlib import Path
import re

from compose import validate

MAX_BYTES = 4096
WORD = r"[A-Za-z][A-Za-z0-9_]{0,31}"
UINT = r"[0-9]{1,10}"
IDENTITY = (
    re.compile(r'VERSION "([A-Za-z0-9_.-]{1,32})"'),
    re.compile(r"NS_\s*:"),
    re.compile(r"BS_\s*:"),
    re.compile(rf"BU_\s*:\s*({WORD})\s+({WORD})"),
    re.compile(rf"BO_\s+({UINT})\s+({WORD}):\s*({UINT})\s+({WORD})"),
    re.compile(rf'SG_\s+({WORD})\s*:\s*({UINT})\|({UINT})@([01])([+-])\s+'
               rf'\(({UINT}),({UINT})\)\s+\[({UINT})\|({UINT})\]\s+"(count)"\s+({WORD})'),
)


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def migrate(raw, expected_sha256):
    require(type(raw) is bytes and 0 < len(raw) <= MAX_BYTES, "source size")
    source_hash = hashlib.sha256(raw).hexdigest()
    require(source_hash == expected_sha256, "source identity mismatch")
    lines = [line.strip() for line in raw.decode("ascii").splitlines() if line.strip()]
    require(len(lines) == len(IDENTITY), "unsupported, extra, or missing DBC statement")
    matches = [pattern.fullmatch(line) for pattern, line in zip(IDENTITY, lines)]
    require(all(matches), "unsupported DBC syntax or semantics")
    source_version, = matches[0].groups()
    nodes = set(matches[3].groups())
    frame_id, frame_name, dlc, tx = matches[4].groups()
    name, bit, width, byte_order, sign, factor, offset, low, high, unit, rx = matches[5].groups()
    frame_id, dlc, bit, width, factor, offset, low, high = map(int, (frame_id, dlc, bit, width, factor, offset, low, high))
    require(0 <= frame_id <= 2047 and 1 <= dlc <= 8, "selected standard frame envelope")
    require(byte_order == "1" and sign == "+" and 1 <= width <= 16 and bit + width <= dlc * 8,
            "unsupported signal layout")
    require(len(nodes) == 2 and nodes == {tx, rx} and tx != rx, "sender/receiver roles")
    require(0 < factor and 0 <= low == offset and high == offset + ((1 << width) - 1) * factor
            and high <= 1000, "integer scale or physical range is not exactly representable")
    # Keep case-exact source names and explicit aliases. Do not normalize distinct names into one key.
    contract = {
        "id": "migrated-count", "version": "1.0.0", "type": "u32",
        "unit": unit, "min": low, "max": high, "quality": "valid_invalid",
        "clock": "node_monotonic", "max_age_ms": 100,
    }
    source_port = {"id": "count", "direction": "output", "contract": contract["id"],
                   "version": contract["version"], "required": False}
    sink_port = dict(source_port, direction="input", required=True)

    def package(name, port):
        return {"id": name, "version": "1.0.0", "memory_bytes": 0, "cpu_permille": 0,
                "ports": [port], "dependencies": [], "placements": ["distributed"]}

    def instance(name):
        return {"id": name, "package": name, "version": "1.0.0", "owns": []}

    plan = {
        "schema": 2, "node": {"id": "migration", "placement": "distributed", "memory_bytes": 1,
                              "cpu_permille": 1, "resources": []},
        "contracts": [contract],
        "packages": [package("source", source_port), package("sink", sink_port)],
        "instances": [instance("source"), instance("sink")],
        "bindings": [{"source": {"instance": "source", "port": "count"},
                      "sink": {"instance": "sink", "port": "count"}}],
    }
    validate(plan)
    return {
        "profile": "synthetic-dbc-word-v1",
        "source_sha256": source_hash,
        "source_version": source_version,
        "frame": {"id": frame_id, "name": frame_name, "length_bytes": dlc},
        "signal": {"name": name, "start_bit": bit, "bits": width, "byte_order": "intel-little-endian",
                   "unsigned": True, "factor": factor, "offset": offset, "minimum": low, "maximum": high,
                   "unit": unit, "initial_value": None, "invalid_value": None},
        "source_roles": {"source": tx, "sink": rx},
        "native_plan": plan,
        "native_semantics_not_supplied_by_dbc": ["quality", "clock", "max_age_ms", "resource_budgets"],
        "binding_implemented": False,
        "unattended_admission": False,
        "independent_review": "OPEN",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dbc", type=Path)
    parser.add_argument("expected_sha256")
    args = parser.parse_args()
    try:
        with args.dbc.open("rb") as stream:
            raw = stream.read(MAX_BYTES + 1)
        result = migrate(raw, args.expected_sha256)
    except (OSError, ValueError) as error:
        parser.exit(2, f"DBC migration refused: {error}\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
