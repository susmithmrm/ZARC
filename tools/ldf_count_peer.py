# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Read the pinned synthetic LDF through an upstream parser and compare raw payload semantics."""
import argparse
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
import tempfile

import ldfparser
from compose import validate

PARSER = "0.26.0"
PINS = {"ldfparser": PARSER, "lark": "1.2.2", "bitstruct": "8.21.0", "Jinja2": "3.1.6", "MarkupSafe": "3.0.2"}
FIXTURE_SHA = "1e1fda57555612e6bdbd0153d971b08e6151f4a6feef2afc330f5cdc87ba08f9"


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def migration_plan():
    contract = {"id": "lin-bench-count", "version": "1.0.0", "type": "u32",
                "unit": "count", "min": 0, "max": 255, "quality": "valid_invalid",
                "clock": "node_monotonic", "max_age_ms": 100}

    def package(name, direction, required):
        port = {"id": "count", "direction": direction, "contract": contract["id"],
                "version": contract["version"], "required": required}
        return {"id": name, "version": "1.0.0", "memory_bytes": 0, "cpu_permille": 0, "ports": [port],
                "dependencies": [], "placements": ["distributed"]}

    return {"schema": 2, "node": {"id": "lin-migration", "placement": "distributed", "memory_bytes": 1,
                                  "cpu_permille": 1, "resources": []},
            "contracts": [contract], "packages": [package("counter", "output", False),
                                                   package("observer", "input", True)],
            "instances": [{"id": name, "package": name, "version": "1.0.0", "owns": []}
                          for name in ("counter", "observer")],
            "bindings": [{"source": {"instance": "counter", "port": "count"},
                          "sink": {"instance": "observer", "port": "count"}}]}


def decode_count(payload):
    need(type(payload) is bytes and len(payload) == 1, "selected payload must be exactly one byte")
    return payload[0]


def run(raw):
    need(type(raw) is bytes and 0 < len(raw) <= 4096 and sha256(raw).hexdigest() == FIXTURE_SHA,
         "unsupported or altered LDF fixture")
    installed = {name: version(name) for name in PINS}
    need(installed == PINS, "actual parser dependency versions differ")
    with tempfile.TemporaryDirectory() as d:
        path = Path(d, "bench.ldf")
        path.write_bytes(raw)
        model = ldfparser.parse_ldf(path=str(path))
    frame, = model.get_unconditional_frames()
    signal, = model.get_signals()
    need(model.get_protocol_version() == ldfparser.LIN_VERSION_2_0
         and model.get_language_version() == ldfparser.LIN_VERSION_2_0
         and frame.name == "BenchFrame" and frame.frame_id == 0x12 and frame.length == 1
         and signal.name == "BenchCount" and signal.width == 8 and signal.init_value == 0
         and frame.signal_map == [(0, signal)] and frame.publisher.name == signal.publisher.name == "BenchCounter"
         and model.get_master().name == "BenchObserver"
         and [node.name for node in signal.subscribers] == ["BenchObserver"],
         "parsed LDF differs from the selected bench scope")
    plan = migration_plan()
    resolved = validate(plan)
    vectors = []
    for value in range(256):
        legacy = bytes(frame.encode_raw({"BenchCount": value}))
        typed = decode_count(legacy)
        need(legacy == bytes((value,)) and frame.decode_raw(bytearray(legacy)) == {"BenchCount": value}
             and typed == value, "legacy and native count payload disagree")
        if value in (0, 17, 127, 128, 255):
            vectors.append({"payload_hex": legacy.hex(), "typed_count": typed})
    return {"schema": 1, "profile": "pinned synthetic LDF bench counter",
            "source_sha256": FIXTURE_SHA, "tool_versions": installed, "raw_vectors_checked": 256,
            "selected_vectors": vectors, "native_plan": plan, "resolved_plan": resolved,
            "legacy_scope": {"frame_name": frame.name, "frame_id": frame.frame_id,
                             "signal": signal.name, "start_bit": 0, "bits": 8, "payload_bytes": 1},
            "native_defaults_not_inferred_from_ldf": ["clock", "quality", "max_age_ms", "resource_budgets"],
            "live_lin_bus": "NOT RUN", "arxml": "OPEN", "independent_integrator": "OPEN",
            "migration_acceptance": "OPEN"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    args = parser.parse_args()
    with args.fixture.open("rb") as source:
        report = run(source.read(4097))
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
