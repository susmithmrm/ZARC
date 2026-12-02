"""Bounded offline recording contract for the thermal reference experiment.

Only logical-time host observations are supported. No live vehicle input,
network authority, physical measurements, or inferred physical state.
"""
import hashlib
import json
from pathlib import Path
import re

SCHEMA = 1
MAX_BYTES = 65536
SCENARIOS = ("nominal", "stale", "invalid", "duplicate")
PROVIDER = "native-host-c-reference"
NATIVE_PROVIDER = "zephyr-native-sim"
NATIVE_LIMITATIONS = "Zephyr native_sim logical inputs; no physical plant, MCU timing, or safety correlation."
LIMITATIONS = "Logical time; no plant, device, physical timing, or safety correlation."
FIELDS = {"generation", "now_ms", "sequence", "measured_ms", "temperature_mc",
          "input_quality", "simulated_demand_permille", "fault"}
CHANNELS = {
    "temperature_mc": ("mC", "int32"),
    "input_quality": ("", "uint8"),
    "simulated_demand_permille": ("permille", "uint16"),
    "fault": ("", "uint8"),
    "sequence": ("count", "uint64"),
    "measured_ms": ("ms", "uint64"),
    "generation": ("count", "uint64"),
    "now_ms": ("ms", "uint64"),
}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result

def reject_constant(value):
    raise ValueError("nonfinite JSON value: " + value)

def loads(raw):
    return json.loads(raw, object_pairs_hook=unique_object, parse_constant=reject_constant)

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def validate_frames(frames):
    require(type(frames) is list and 0 < len(frames) <= 120, "frame count")
    for i, frame in enumerate(frames):
        require(type(frame) is dict and set(frame) == FIELDS, "frame schema")
        require(all(type(v) is int for v in frame.values()), "integer frame fields")
        require(frame["generation"] == i, "missing or repeated observation generation")
        require(0 <= frame["now_ms"] <= 86400000, "logical time range")
        require(i == 0 or frame["now_ms"] > frames[i-1]["now_ms"], "observation time order")
        require(0 <= frame["sequence"] <= 2**64-1 and
                0 <= frame["measured_ms"] <= 2**64-1, "raw sample metadata")
        require(-2**31 <= frame["temperature_mc"] <= 2**31-1, "raw value range")
        require(frame["input_quality"] in (0, 1), "quality code")
        require(frame["simulated_demand_permille"] in (0, 1000), "reference demand")
        require(0 <= frame["fault"] <= 9, "fault code")
    return frames

def validate(record):
    common = {"schema", "provider", "scenario", "binary_sha256", "source_commit",
              "controller", "clock", "limitations", "frames", "qualification_asserted"}
    require(type(record) is dict and type(record.get("schema")) is int, "recording schema")
    schema=record["schema"]
    require(schema in (SCHEMA,2), "schema version")
    require(set(record)==(common if schema==SCHEMA else common|{"provider_details"}), "recording fields")
    provider=PROVIDER if schema==SCHEMA else NATIVE_PROVIDER
    limits=LIMITATIONS if schema==SCHEMA else NATIVE_LIMITATIONS
    require(record["provider"]==provider and record["scenario"] in SCENARIOS,
            "unsupported provider or scenario")
    if schema==2:
        details=record["provider_details"]
        require(type(details) is dict and set(details)=={"zephyr_commit","manifest_sha256","board"}, "native metadata")
        require(details["board"]=="native_sim/native/64" and
                type(details["zephyr_commit"]) is str and re.fullmatch(r"[0-9a-f]{40}",details["zephyr_commit"]) and
                type(details["manifest_sha256"]) is str and re.fullmatch(r"[0-9a-f]{64}",details["manifest_sha256"]),
                "native identity")
    require(type(record["binary_sha256"]) is str and
            re.fullmatch(r"[0-9a-f]{64}", record["binary_sha256"]), "binary identity")
    require(type(record["source_commit"]) is str and
            re.fullmatch(r"[0-9a-f]{40}", record["source_commit"]), "source identity")
    require(record["controller"] == "thermal-reference" and record["clock"] == "logical-ms"
            and record["limitations"] == limits and
            record["qualification_asserted"] is False, "scope or provenance")
    validate_frames(record["frames"])
    return record

def load(path):
    with Path(path).open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    require(0 < len(raw) <= MAX_BYTES, "recording size")
    return validate(loads(raw.decode("utf-8")))

def save(record, path):
    validate(record)
    data = json.dumps(record, sort_keys=True, indent=2, allow_nan=False) + "\n"
    require(len(data.encode("utf-8")) <= MAX_BYTES, "recording size")
    with Path(path).open("x", encoding="utf-8") as stream:
        stream.write(data)
