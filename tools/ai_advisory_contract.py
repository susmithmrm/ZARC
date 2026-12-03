# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Illustrative local contract for synthetic advisory data, not an AI runtime."""
import argparse
import json
import re
import sys
from pathlib import Path

MAX_TIME = 2**53 - 1
MAX_BYTES = 4096
MAX_SAMPLE_AGE_MS = 100
MAX_ADVISORY_LIFETIME_MS = 250
MIN_CONFIDENCE_PERMILLE = 700
PREPROCESSING = "temperature-v1"
SCHEMA = "thermal-advice-v1"
SOURCES = {"synthetic-thermal"}
CHANNELS = {
    "local": ("fixture-local", "a" * 64),
    "external": ("fixture-external", "b" * 64),
}
ADVICE = {"REVIEW_SAMPLE", "NO_REVIEW"}
SAMPLE_FIELDS = {"source", "quality", "unit", "sample_ms", "preprocessing", "value"}
OUTPUT_FIELDS = {
    "allocation", "provider", "model_digest", "epoch", "schema", "generated_ms",
    "valid_until_ms", "confidence_permille", "semantics", "advice",
}
EPOCH = re.compile(r"[a-f0-9]{32}\Z")


def integer(value, minimum, maximum):
    return type(value) is int and minimum <= value <= maximum


def epoch(value):
    return type(value) is str and EPOCH.fullmatch(value) is not None


def member(value, values):
    return type(value) is str and value in values


def result(status, reason):
    return {"status": status, "reason": reason, "advisory_only": True, "value": None}


def assess_sample(sample, now_ms):
    if not integer(now_ms, 0, MAX_TIME):
        raise ValueError("invalid caller clock")
    if type(sample) is not dict or set(sample) != SAMPLE_FIELDS:
        return result("UNAVAILABLE", "sample schema")
    if not member(sample["source"], SOURCES):
        return result("UNAVAILABLE", "sample provenance")
    if sample["unit"] != "milli-Celsius" or sample["preprocessing"] != PREPROCESSING:
        return result("UNAVAILABLE", "units or preprocessing")
    if not integer(sample["sample_ms"], 0, now_ms):
        return result("UNAVAILABLE", "sample time")
    if now_ms - sample["sample_ms"] > MAX_SAMPLE_AGE_MS:
        return result("UNAVAILABLE", "stale sample")
    if not integer(sample["value"], -40000, 125000):
        return result("UNAVAILABLE", "sample outside fixture domain")
    if sample["quality"] == "DEGRADED":
        return result("LOW_CONFIDENCE", "degraded sample")
    if sample["quality"] != "GOOD":
        return result("UNAVAILABLE", "sample quality")
    return {"status": "AVAILABLE_INPUT", "reason": None, "advisory_only": True,
            "value": sample["value"]}


def assess_advice(output, now_ms, current_epochs):
    if (not integer(now_ms, 0, MAX_TIME) or type(current_epochs) is not dict
            or set(current_epochs) != set(CHANNELS)
            or not all(epoch(value) for value in current_epochs.values())):
        raise ValueError("invalid trusted caller clock or provider epoch context")
    if type(output) is not dict or set(output) != OUTPUT_FIELDS:
        return result("UNAVAILABLE", "advice schema")
    allocation = output["allocation"]
    if not member(allocation, CHANNELS):
        return result("UNAVAILABLE", "undeclared allocation")
    provider, digest = CHANNELS[allocation]
    if (output["provider"] != provider or output["model_digest"] != digest
            or output["schema"] != SCHEMA):
        return result("UNAVAILABLE", "provider, model or schema mismatch")
    if output["epoch"] != current_epochs[allocation]:
        return result("UNAVAILABLE", "stale provider epoch")
    generated = output["generated_ms"]
    expiry = output["valid_until_ms"]
    if (not integer(generated, 0, now_ms) or not integer(expiry, generated, MAX_TIME)
            or expiry - generated > MAX_ADVISORY_LIFETIME_MS):
        return result("UNAVAILABLE", "invalid validity window")
    if now_ms > expiry:
        return result("UNAVAILABLE", "expired advice")
    if output["semantics"] != "ADVISORY_ONLY" or not member(output["advice"], ADVICE):
        return result("UNAVAILABLE", "undeclared advisory semantics")
    confidence = output["confidence_permille"]
    if not integer(confidence, 0, 1000):
        return result("UNAVAILABLE", "invalid confidence")
    if confidence < MIN_CONFIDENCE_PERMILLE:
        return result("LOW_CONFIDENCE", "below fixture confidence floor")
    return {"status": "USABLE_ADVICE", "reason": None, "advisory_only": True,
            "value": output["advice"]}


def unique_object(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("duplicate JSON field")
        out[key] = value
    return out


def invalid_constant(value):
    raise ValueError(f"non-JSON constant: {value}")


def load_record(path):
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("advisory fixture exceeds byte budget")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object,
                      parse_constant=invalid_constant)


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("kind", choices=("sample", "advice"))
    cli.add_argument("record", type=Path)
    cli.add_argument("--now-ms", type=int, required=True)
    cli.add_argument("--local-epoch")
    cli.add_argument("--external-epoch")
    args = cli.parse_args(argv)
    try:
        record = load_record(args.record)
        if args.kind == "sample":
            response = assess_sample(record, args.now_ms)
        else:
            response = assess_advice(record, args.now_ms, {
                "local": args.local_epoch, "external": args.external_epoch,
            })
    except (ValueError, OSError, RecursionError) as exc:
        print(f"invalid advisory fixture: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(response, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
