# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Validate a toy int8 model artifact against its separately declared metadata."""
import argparse
import hashlib
import hmac
import json
from pathlib import Path
import re
import sys

MAX_BYTES = 4096
BLOB_FIELDS = {"schema", "operator", "input_shape", "output_shape", "parameters"}
META_FIELDS = {"schema", "artifact_sha256", "input", "output", "preprocessing",
               "precision", "runtime", "provenance"}
PORT_FIELDS = {"name", "shape", "dtype"}
PROVENANCE_FIELDS = {"origin", "source_revision", "generator"}
HEX = re.compile(r"[0-9a-f]{64}\Z")
REVISION = re.compile(r"[0-9a-f]{40}\Z")
FIXTURE_PRECISION = "int8"
FIXTURE_OPERATOR = "AFFINE_I8"
FIXTURE_RUNTIME = "synthetic-int8-reader/1"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def no_duplicates(pairs):
    out = {}
    for key, value in pairs:
        require(key not in out, "duplicate JSON field")
        out[key] = value
    return out


def invalid_constant(value):
    raise ValueError("unsupported JSON constant")


def decode(raw):
    require(type(raw) is bytes and 0 < len(raw) <= MAX_BYTES, "invalid fixture byte length")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=no_duplicates,
                      parse_constant=invalid_constant)


def shape(value):
    return type(value) is list and len(value) == 1 and type(value[0]) is int and value[0] == 1


def exact_fields(value, fields):
    return type(value) is dict and value.keys() == fields


def valid_pattern(value, pattern):
    return type(value) is str and pattern.fullmatch(value) is not None


def check_port(port, name, model_shape):
    require(exact_fields(port, PORT_FIELDS) and port["name"] == name
            and port["dtype"] == FIXTURE_PRECISION and shape(port["shape"])
            and port["shape"] == model_shape, f"incompatible {name} schema")


def validate(artifact_bytes, manifest_bytes):
    manifest = decode(manifest_bytes)
    require(exact_fields(manifest, META_FIELDS)
            and manifest["schema"] == "zarc-fixture-manifest/1", "unknown manifest schema")
    require(type(artifact_bytes) is bytes and 0 < len(artifact_bytes) <= MAX_BYTES,
            "invalid artifact byte length")
    actual_sha256 = hashlib.sha256(artifact_bytes).hexdigest()
    declared_sha256 = manifest["artifact_sha256"]
    require(valid_pattern(declared_sha256, HEX)
            and hmac.compare_digest(actual_sha256, declared_sha256), "artifact digest mismatch")
    artifact = decode(artifact_bytes)
    require(exact_fields(artifact, BLOB_FIELDS)
            and artifact["schema"] == "zarc-fixture-affine/1", "unknown artifact schema")
    require(artifact["operator"] == FIXTURE_OPERATOR, "unsupported model operation")
    require(shape(artifact["input_shape"]) and shape(artifact["output_shape"]),
            "unsupported artifact shape")
    params = artifact["parameters"]
    require(type(params) is list and len(params) == 2
            and all(type(value) is int and -128 <= value <= 127 for value in params),
            "invalid fixture parameters")
    check_port(manifest["input"], "input", artifact["input_shape"])
    check_port(manifest["output"], "output", artifact["output_shape"])
    require(manifest["preprocessing"] == "identity-int8/1", "incompatible preprocessing version")
    require(manifest["precision"] == FIXTURE_PRECISION, "unsupported precision")
    require(manifest["runtime"] == FIXTURE_RUNTIME, "incompatible runtime")
    prov = manifest["provenance"]
    require(exact_fields(prov, PROVENANCE_FIELDS) and prov["origin"] == "SYNTHETIC"
            and valid_pattern(prov["source_revision"], REVISION)
            and prov["generator"] == "zarc-affine-fixture/1", "invalid provenance metadata")
    return {"status": "MATCHED_SYNTHETIC_ARTIFACT_ONLY", "artifact_sha256": actual_sha256,
            "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(), "operator": FIXTURE_OPERATOR,
            "runtime": FIXTURE_RUNTIME, "authenticity_verified": False, "admitted": False}


def limited_read(path):
    with path.open("rb") as stream:
        return stream.read(MAX_BYTES + 1)


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("artifact", type=Path)
    cli.add_argument("manifest", type=Path)
    args = cli.parse_args(argv)
    try:
        report = validate(limited_read(args.artifact), limited_read(args.manifest))
    except (ValueError, OSError, RecursionError) as exc:
        print(f"invalid model fixture: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
