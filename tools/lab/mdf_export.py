"""Optional offline MDF 4.10 export of bounded ZARC bench recordings.

Producer-declared observations are not authenticated or qualified measurements.
No network, ECU access, embedded dependency or actuator operation is provided.
"""
import argparse
from collections import defaultdict
from importlib.metadata import version
import json
import math
import os
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "host"))
from evidence_io import loads, read_bytes
from telemetry_bridge import SIMULATED_CHANNEL_SPECS

PROVIDER_VERSION = "8.8.26"
MDF_VERSION = "4.10"
MAX_INPUT = 1024 * 1024
MAX_FRAMES = 120
MAX_CHANNELS = 50
# No conversion to vehicle speed, physical position or other inferred quantity.
QUALITY = {"VALID": 1, "STALE": 2, "FAULT": 3, "UNKNOWN": 0}
SPECS = {row[0]: (row[5], row[6], row[7]) for row in SIMULATED_CHANNEL_SPECS}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def parse_recording(raw):
    """Return producer-declared channels; refuse ambiguous or lossy inputs."""
    require(isinstance(raw, bytes) and 0 < len(raw) <= MAX_INPUT, "recording size")
    record = loads(raw.decode("utf-8"))
    require(isinstance(record, dict)
            and set(record) == {"schema", "provenance", "frames"}
            and type(record["schema"]) is int and record["schema"] == 3
            and record["provenance"] == "recorded_bench_observations",
            "unsupported recording schema or provenance")
    frames = record["frames"]
    require(isinstance(frames, list) and 0 < len(frames) <= MAX_FRAMES, "frame count")
    channels = defaultdict(list)
    for frame in frames:
        require(isinstance(frame, dict)
                and set(frame) == {"schema", "provenance", "channels"}
                and type(frame["schema"]) is int and frame["schema"] == 2
                and frame["provenance"] == "external_bench_observation",
                "unsupported frame schema or provenance")
        rows = frame["channels"]
        require(isinstance(rows, list) and len(rows) <= MAX_CHANNELS, "channel count")
        seen = set()
        for row in rows:
            require(isinstance(row, dict)
                    and set(row) == {"id", "unit", "value", "quality",
                                     "captured_at_ms", "source"}, "channel fields")
            ident = row["id"]
            require(isinstance(ident, str) and ident in SPECS and ident not in seen,
                    "unknown or duplicate channel")
            seen.add(ident)
            unit, low, high = SPECS[ident]
            value, tick, quality, source = (row[k] for k in
                ("value", "captured_at_ms", "quality", "source"))
            require(row["unit"] == unit and type(value) in (int, float)
                    and low <= value <= high and math.isfinite(value)
                    and (unit not in ("state", "count") or value == int(value)),
                    "invalid unit or value")
            require(type(tick) is int and 0 <= tick <= 2**53 - 1
                    and isinstance(quality, str) and quality in QUALITY
                    and isinstance(source, str) and source.strip()
                    and len(source) <= 120 and not any(ord(c) < 32 for c in source),
                    "invalid capture metadata")
            previous = channels[ident][-1] if channels[ident] else None
            if previous is not None:
                require(previous["source"] == source, "source changed within channel")
                require(tick >= previous["captured_at_ms"], "channel time regressed")
                if tick == previous["captured_at_ms"]:
                    require(row == previous, "conflicting sample at same capture time")
                    continue
            channels[ident].append(row.copy())
    require(bool(channels), "empty recording")
    return dict(sorted(channels.items()))


def export_mdf(raw, output):
    """Write one group per channel, preserving exact capture milliseconds and quality."""
    channels = parse_recording(raw)
    output = Path(output)
    require(output.suffix.lower() == ".mf4" and not output.exists(),
            "output must be a new .mf4 file")
    require(version("asammdf") == PROVIDER_VERSION, "unsupported asammdf version")
    import numpy as np
    from asammdf import MDF, Signal
    origin = min(r["captured_at_ms"] for rows in channels.values() for r in rows)
    # Reject recordings whose relative floating-point time cannot represent ms.
    require(all(r["captured_at_ms"] - origin <= 86400000
                for rows in channels.values() for r in rows), "recording exceeds 24 h")
    with tempfile.TemporaryDirectory(dir=output.parent) as directory:
        temporary = Path(directory) / "recording.mf4"
        with MDF(version=MDF_VERSION) as mdf:
            for ident, rows in channels.items():
                absolute = np.array([r["captured_at_ms"] for r in rows], dtype=np.uint64)
                relative = (absolute - origin).astype(np.float64) / 1000.0
                metadata = json.dumps({
                    "schema": 1, "provenance": "producer_declared_bench_recording",
                    "source": rows[0]["source"], "origin_epoch_ms": origin,
                    "quality_codes": QUALITY, "qualified_measurement": False,
                    "missing_samples": "not interpolated",
                }, ensure_ascii=True, sort_keys=True)
                values = np.array([r["value"] for r in rows], dtype=np.float64)
                quality = np.array([QUALITY[r["quality"]] for r in rows], dtype=np.uint8)
                mdf.append([
                    Signal(samples=values, timestamps=relative, name=ident,
                           unit=rows[0]["unit"], comment=metadata),
                    Signal(samples=quality, timestamps=relative, name=ident + "_quality",
                           unit="", comment=metadata),
                    Signal(samples=absolute, timestamps=relative, name=ident + "_epoch_ms",
                           unit="ms", comment=metadata),
                ], common_timebase=True)
            mdf.save(temporary, overwrite=False)
        # Exclusive, atomic publication; never replace an existing recording.
        os.link(temporary, output)
    return {"format": MDF_VERSION, "channels": len(channels),
            "samples": sum(map(len, channels.values())),
            "provenance": "producer_declared_bench_recording",
            "qualification_asserted": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    try:
        result = export_mdf(read_bytes(args.recording, MAX_INPUT), args.output)
    except (OSError, ValueError, ImportError) as error:
        parser.exit(1, "Rejected: " + str(error) + "\n")
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
