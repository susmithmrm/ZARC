# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Validate public metadata for a synthetic supplier component exchange."""
import argparse
import hashlib
import json
from pathlib import Path
import re

from component_exchange import conformance
from lab_recording import loads
from scoped_evidence import canonical, sha


PROFILE = "composition-v2-local"
MAX_BYTES = 64 * 1024
FIELDS = {
    "schema", "component", "version", "owner", "interface", "dependencies",
    "build_profile", "license", "notice_sha256", "limitations", "composition_sha256",
}


def _require(condition, detail):
    if not condition:
        raise ValueError(detail)


def _token(value):
    return type(value) is str and re.fullmatch(r"[a-z][a-z0-9_-]{0,63}", value) is not None


def _version(value):
    return type(value) is str and re.fullmatch(r"(?:0|[1-9][0-9]{0,5})(?:\.(?:0|[1-9][0-9]{0,5})){2}", value) is not None


def _unique(items):
    return len(items) == len(set(items))


def _dependencies(items):
    _require(type(items) is list and len(items) <= 16, "dependency list")
    result = []
    for item in items:
        _require(type(item) is dict and set(item) == {"id", "version"}
                 and _token(item["id"]) and _version(item["version"]), "dependency identity")
        result.append((item["id"], item["version"]))
    _require(_unique(result), "duplicate dependency")
    return sorted(result)


def _ports(items):
    _require(type(items) is list and 1 <= len(items) <= 16, "interface list")
    result = []
    for item in items:
        _require(type(item) is dict and set(item) == {"id", "direction", "contract", "version", "required"}
                 and _token(item["id"]) and _token(item["contract"])
                 and _version(item["version"]) and item["direction"] in ("input", "output")
                 and type(item["required"]) is bool, "port interface")
        result.append((item["id"], item["direction"], item["contract"], item["version"], item["required"]))
    _require(_unique([record[0] for record in result]), "duplicate port")
    return sorted(result)


def check(packet, composition, notice):
    """Check declared metadata against the actual composition validator; execute no package payload."""
    _require(type(packet) is dict and set(packet) == FIELDS and type(packet["schema"]) is int
             and packet["schema"] == 1, "packet schema")
    _require(_token(packet["component"]) and _version(packet["version"]) and _token(packet["owner"]),
             "owner or package identity")
    _require(packet["build_profile"] == PROFILE, "unsupported build profile")
    _require(packet["license"] == "MIT" and type(notice) is bytes and 0 < len(notice) <= MAX_BYTES
             and b"MIT License" in notice and hashlib.sha256(notice).hexdigest() == packet["notice_sha256"],
             "declared MIT notice identity")
    _require(type(packet["limitations"]) is list and 1 <= len(packet["limitations"]) <= 8
             and all(type(value) is str and 0 < len(value.strip()) <= 160 for value in packet["limitations"]),
             "missing or invalid limitations")
    dependencies = _dependencies(packet["dependencies"])
    ports = _ports(packet["interface"])
    _require(type(composition) is dict and sha(canonical(composition)) == packet["composition_sha256"],
             "composition identity")
    result = conformance(composition, packet["composition_sha256"], packet["component"], packet["version"])
    _require(result["status"] == "COMPATIBLE_WITH_FIXTURE", "incompatible composition: " + result["reason"])
    _require(any((item["id"], item["version"]) == (packet["component"], packet["version"])
                 for item in result["result"]["instance_packages"].values()),
             "declared component is not instantiated")
    [selected] = [item for item in composition["packages"]
                  if (item["id"], item["version"]) == (packet["component"], packet["version"])]
    _require(_dependencies(selected["dependencies"]) == dependencies, "dependency declarations differ")
    _require(_ports(selected["ports"]) == ports, "interface declarations differ")
    return {
        "status": "METADATA_AND_LOCAL_COMPOSITION_CHECKED",
        "packet_sha256": sha(canonical(packet)),
        "composition_sha256": packet["composition_sha256"],
        "conformance_sha256": sha(canonical(result)),
        "component": packet["component"],
        "version": packet["version"],
        "declared_owner": packet["owner"],
        "declared_license": packet["license"],
        "limitations": list(packet["limitations"]),
        "independent_review": "OPEN",
        "authorization_asserted": False,
    }


def _read(path):
    with path.open("rb") as stream:
        payload = stream.read(MAX_BYTES + 1)
    _require(0 < len(payload) <= MAX_BYTES, "fixture size")
    return payload


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    parser.add_argument("composition", type=Path)
    parser.add_argument("notice", type=Path)
    args = parser.parse_args()
    try:
        result = check(loads(_read(args.packet).decode("utf-8")),
                       loads(_read(args.composition).decode("utf-8")), _read(args.notice))
    except (ValueError, OSError) as exc:
        parser.exit(2, f"supplier fixture refused: {exc}\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
