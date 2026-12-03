# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Trusted-local engineering view of admitted typed historical data."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

from lab_recording import load, validate
from reference_lab import verify_oracle

PROFILE = "thermal-engineering-read-v1"
CHANNELS = {
    "temperature": {"type": "int32", "unit": "mC", "nullable": True},
    "fixture-quality": {"type": "uint8", "unit": "fixture-code", "nullable": False},
    "logical-time": {"type": "uint64", "unit": "logical-ms", "nullable": False},
}
VIEWS = {
    "measurement-reader": ("temperature", "fixture-quality", "logical-time"),
    "timing-reader": ("logical-time",),
}


def digest(value):
    canonical = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return sha256(canonical.encode("ascii")).hexdigest()


def request(record, role, profile, operation, channel=None, generation=None):
    standard = {"profile": PROFILE, "result": None, "control_authority": False,
                "calibration_authority": "UNALLOCATED", "current_measurement": False}
    if type(role) is not str or role not in VIEWS:
        return {**standard, "status": "NOT_ADMITTED"}
    if profile != PROFILE:
        return {**standard, "status": "PROFILE_MISMATCH"}
    validate(record)
    verify_oracle(record["frames"], record["scenario"])
    fields = VIEWS[role]
    scope_sha = digest({"profile": PROFILE, "operations": ["describe", "read"],
                        "fields": {name: CHANNELS[name] for name in fields}})
    standard.update(scope_sha256=scope_sha, reference_sha256=digest(record))
    if operation == "describe":
        return {**standard, "status": "RECORDED_SCOPE",
                "result": {"operations": ["describe", "read"],
                           "fields": {name: CHANNELS[name].copy() for name in fields}}}
    if operation != "read" or channel not in fields:
        return {**standard, "status": "NOT_ADMITTED"}
    frames = record["frames"]
    if type(generation) is not int or not 0 <= generation < len(frames):
        return {**standard, "status": "UNAVAILABLE_GENERATION"}
    frame = frames[generation]
    if channel == "temperature":
        value = frame["temperature_mc"] if frame["input_quality"] == 1 else None
    else:
        value = frame[{"fixture-quality": "input_quality", "logical-time": "now_ms"}[channel]]
    return {**standard, "status": "UNAVAILABLE_QUALITY" if value is None else "RECORDED_VALUE",
            "result": {"generation": generation, "type": CHANNELS[channel]["type"],
                       "unit": CHANNELS[channel]["unit"], "value": value}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", type=Path)
    parser.add_argument("--role", required=True)
    parser.add_argument("--profile", required=True)
    parser.add_argument("operation", choices=("describe", "read"))
    parser.add_argument("--channel")
    parser.add_argument("--generation", type=int)
    args = parser.parse_args()
    record = load(args.recording)
    print(json.dumps(request(record, args.role, args.profile, args.operation,
                             args.channel, args.generation), sort_keys=True))


if __name__ == "__main__":
    main()
