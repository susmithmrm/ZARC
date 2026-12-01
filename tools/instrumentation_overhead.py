# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""RT-033 paired instrumentation-overhead arithmetic for declared observations."""
import argparse
import hashlib
from pathlib import Path
import re
import sys

from evidence_io import dumps, loads, read_bytes
from verification_categories import exact, require, text

IDENTITY = ("commit", "configuration", "hardware", "toolchain", "workload",
            "measurement_method", "duration_us", "build_pair_ref")
METRICS = ("latency_us", "jitter_us", "cpu_permille", "ram_bytes", "flash_bytes",
           "collection_bytes_per_second")
MAX = (1 << 63) - 1


def integer(value, low=0, high=MAX):
    return type(value) is int and low <= value <= high


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def audit(disabled, enabled, disabled_image, enabled_image):
    fields = (*IDENTITY, "schema", "tracing_enabled", "image_sha256", "measurements")
    for row, expected, raw in ((disabled, False, disabled_image), (enabled, True, enabled_image)):
        exact(row, fields, "measurement record")
        require(type(row["schema"]) is int and row["schema"] == 1, "invalid schema")
        require(row["tracing_enabled"] is expected, "wrong instrumentation state")
        require(isinstance(row["commit"], str) and re.fullmatch(r"[0-9a-f]{40}", row["commit"]),
                "invalid commit")
        for key in IDENTITY[1:]:
            require(integer(row[key], 1) if key == "duration_us" else text(row[key]),
                    "invalid paired identity: " + key)
        require(bool(raw) and row["image_sha256"] == digest(raw), "image digest mismatch")
        exact(row["measurements"], METRICS, "metrics")
        for name, value in row["measurements"].items():
            exact(value, ("value", "uncertainty", "raw_ref"), name)
            high = 1000 if name == "cpu_permille" else MAX
            require(integer(value["value"], 0, high) and integer(value["uncertainty"])
                    and text(value["raw_ref"]), "invalid measurement: " + name)
    require(all(disabled[k] == enabled[k] for k in IDENTITY), "incompatible paired workload/build identity")
    require(disabled["image_sha256"] != enabled["image_sha256"], "identical instrumented image")
    metrics = {}
    for name in METRICS:
        off, on = disabled["measurements"][name], enabled["measurements"][name]
        delta = on["value"] - off["value"]
        uncertainty = on["uncertainty"] + off["uncertainty"]
        metrics[name] = {"disabled": off, "enabled": on, "delta": delta,
                         "delta_bounds": [delta - uncertainty, delta + uncertainty],
                         "overhead_basis_points_floor": (
                             delta * 10000 // off["value"] if off["value"] else None)}
    return {"schema": 1, "requirement": "ZARC-RT-033",
            "status": "CANDIDATE_INSTRUMENTATION_COMPARISON_NOT_ACCEPTED",
            "identity": {key: disabled[key] for key in IDENTITY},
            "image_sha256": {"disabled": disabled["image_sha256"], "enabled": enabled["image_sha256"]},
            "metrics": metrics, "approval_asserted": False, "limitations": [
                "Distinct image hashes and matching declared metadata do not prove only instrumentation changed.",
                "Actual selectable tracing build configuration, measurement acquisition and approved workload remain external.",
                "Additive uncertainty bounds are declared worst-case intervals, not statistical confidence intervals.",
                "No measured result, resource admission or approved overhead threshold is inferred.",
            ]}


def audit_files(disabled, enabled, disabled_image, enabled_image):
    off, on = read_bytes(disabled), read_bytes(enabled)
    result = audit(loads(off.decode("utf-8")), loads(on.decode("utf-8")),
                   read_bytes(disabled_image), read_bytes(enabled_image))
    result["record_sha256"] = {"disabled": digest(off), "enabled": digest(on)}
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("disabled", "enabled", "disabled-image", "enabled-image"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        result = audit_files(args.disabled, args.enabled, args.disabled_image, args.enabled_image)
    except (OSError, ValueError, TypeError) as error:
        print("Rejected:", error, file=sys.stderr)
        return 2
    print(dumps(result, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
