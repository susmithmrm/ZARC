# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Project an exact synthetic reference recording to a read-only CSV exchange."""

import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from lab_recording import load, loads, require, validate
from reference_lab import verify_oracle

PROFILE = "zarc-thermal-recorded-csv-1"
PEER_VERSION = "1.4.4"
AUTHORITY = "historical-observation-only"
MAX_CSV = 16384
MAX_MANIFEST = 4096
FIELDS = (
    ("generation", "UBIGINT", "count", False),
    ("logical_ms", "UBIGINT", "ms", False),
    ("input_quality", "UTINYINT", "fixture-code", False),
    ("reported_temperature_mc", "INTEGER", "mC", True),
    ("observed_fault", "UTINYINT", "fixture-code", False),
)
HEADER = (",".join(f[0] for f in FIELDS) + "\r\n").encode("ascii")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def identity(value):
    return sha256(value).hexdigest()


def projected(record):
    validate(record)
    verify_oracle(record["frames"], record["scenario"])
    return [(f["generation"], f["now_ms"], f["input_quality"],
             f["temperature_mc"] if f["input_quality"] == 1 else None, f["fault"])
            for f in record["frames"]]


def manifest(record, payload, rows):
    return {
        "profile": PROFILE,
        "direction": "reference-export",
        "authority": AUTHORITY,
        "current_measurement": False,
        "control_authority": False,
        "clock": "recorded-logical-ms",
        "fields": [{"name": n, "type": t, "unit": unit, "nullable": nullable}
                   for n, t, unit, nullable in FIELDS],
        "recording_sha256": identity(canonical(record)),
        "artifact_sha256": identity(payload),
        "source_commit": record["source_commit"],
        "binary_sha256": record["binary_sha256"],
        "rows": len(rows),
    }


def export(record, destination):
    rows = projected(record)
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, dialect="excel", lineterminator="\r\n")
    writer.writerow([f[0] for f in FIELDS])
    writer.writerows(rows)
    payload = stream.getvalue().encode("ascii")
    require(payload.startswith(HEADER) and len(payload) <= MAX_CSV, "CSV export bounds")
    destination = Path(destination)
    destination.mkdir()
    with (destination / "observations.csv").open("xb") as target:
        target.write(payload)
    with (destination / "manifest.json").open("xb") as target:
        target.write(canonical(manifest(record, payload, rows)) + b"\n")


def bounded_bytes(path, limit):
    with path.open("rb") as stream:
        raw = stream.read(limit + 1)
    require(0 < len(raw) <= limit, "artifact size")
    return raw


def verify(record, source):
    import duckdb

    require(duckdb.__version__ == PEER_VERSION, "unsupported DuckDB peer release")
    source = Path(source)
    raw_declared = bounded_bytes(source / "manifest.json", MAX_MANIFEST)
    declared = loads(raw_declared.decode("ascii"))
    require(type(declared) is dict and declared.get("profile") == PROFILE, "unsupported CSV profile")
    payload = bounded_bytes(source / "observations.csv", MAX_CSV)
    require(payload.startswith(HEADER), "CSV header mismatch")
    rows = projected(record)
    # Exact canonical comparison preserves JSON bool/int distinctions.
    require(raw_declared == canonical(manifest(record, payload, rows)) + b"\n", "CSV identity or scope mismatch")
    # Read a bounded byte snapshot, not a mutable caller path or glob pattern.
    with TemporaryDirectory() as work:
        snapshot = Path(work) / "observations.csv"
        snapshot.write_bytes(payload)
        with duckdb.connect(":memory:", config={"threads": 1}) as reader:
            reader.execute("SET preserve_insertion_order = true")
            dataset = reader.read_csv(
                str(snapshot), columns={name: dtype for name, dtype, _, _ in FIELDS},
                auto_detect=False, delimiter=",", header=True,
                ignore_errors=False, strict_mode=True, parallel=False,
            )
            require(dataset.columns == [f[0] for f in FIELDS] and
                    [str(t) for t in dataset.types] == [f[1] for f in FIELDS], "peer column contract")
            require(dataset.fetchall() == rows, "peer observation semantics")
    return {**declared, "peer": "DuckDB CSV", "peer_version": duckdb.__version__,
            "observations_withheld_for_quality": sum(row[3] is None for row in rows),
            "qualification_asserted": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["export", "verify"])
    parser.add_argument("recording", type=Path)
    parser.add_argument("exchange_dir", type=Path)
    args = parser.parse_args()
    record = load(args.recording)
    if args.mode == "export":
        export(record, args.exchange_dir)
    else:
        print(json.dumps(verify(record, args.exchange_dir), sort_keys=True))


if __name__ == "__main__":
    main()
