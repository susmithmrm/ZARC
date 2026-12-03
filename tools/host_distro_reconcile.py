# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Reconcile byte-identical controller results from two selected Ubuntu runners."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import re
import subprocess

from host_adapter_comparison import parse_sse
from lab_recording import SCENARIOS, loads, require
from reference_lab import verify_oracle

SELECTED = {"22.04", "24.04"}
ADAPTERS = ["direct-process-ndjson", "loopback-live-sse"]


def read(path, limit=65536):
    require(path.is_file() and not path.is_symlink() and 0 < path.stat().st_size <= limit,
            f"missing or oversized evidence: {path.name}")
    return path.read_bytes()


def obj(path):
    value = loads(read(path).decode("utf-8"))
    require(type(value) is dict, f"invalid evidence object: {path.name}")
    return value


def build_provenance(root, binary, output):
    revision = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    out = subprocess.check_output(["readelf", "-lW", str(binary)], text=True)
    require("INTERP" not in out and "DYNAMIC" not in out, "expected static ELF without interpreter")
    data = read(binary, 4 * 1024 * 1024)
    require(data[:7] == b"\x7fELF\x02\x01\x01" and data[18:20] == b"\x3e\x00", "expected x86-64 ELF")
    (output / "elf-program-headers.txt").write_text(out, encoding="utf-8")
    return {"source_commit": revision, "artifact_sha256": hashlib.sha256(data).hexdigest(),
            "format": "STATIC_LINUX_X86_64_ELF", "size_bytes": len(data)}


def host(version, artifact, source, binary):
    release = platform.freedesktop_os_release()
    require(version in SELECTED and release.get("ID") == "ubuntu" and release.get("VERSION_ID") == version
            and platform.machine() == "x86_64", "runner does not match selected Ubuntu configuration")
    built = obj(artifact)
    require(built.get("source_commit") == source and built.get("format") == "STATIC_LINUX_X86_64_ELF"
            and built.get("artifact_sha256") == hashlib.sha256(read(binary, 4 * 1024 * 1024)).hexdigest(),
            "runner controller identity differs from builder")
    return {"version": version, "id": release["ID"], "kernel": platform.release(),
            "machine": platform.machine(), "python": platform.python_version(),
            "source_commit": source, "artifact_sha256": built["artifact_sha256"]}


def identify(summary, expected, version, source, artifact):
    require(expected.get("version") == version and expected.get("id") == "ubuntu"
            and expected.get("machine") == "x86_64" and expected.get("kernel")
            and expected.get("source_commit") == source and expected.get("artifact_sha256") == artifact,
            "runner identity discrepancy")
    require(summary.get("source_commit") == source and summary.get("artifact_sha256") == artifact
            and summary.get("semantic_match") == "EXACT_LOGICAL_FRAMES" and summary.get("adapters") == ADAPTERS
            and summary.get("verified_live_methods") == {"GET": 200, "POST": 405}
            and summary.get("qualification_asserted") is False
            and summary.get("physical_execution") == "NOT RUN", "adapter summary identity or authority")
    rows = summary["scenarios"]
    require([row["scenario"] for row in rows] == list(SCENARIOS) and all(row["frames"] == 5 for row in rows),
            "scenario list or frame count")
    return {row["scenario"]: row["live_execution_id"] for row in rows}


def compare(captures, build, source):
    src = obj(build)
    artifact = src["artifact_sha256"]
    require(src["source_commit"] == source and src["format"] == "STATIC_LINUX_X86_64_ELF"
            and type(artifact) is str and re.fullmatch(r"[a-f0-9]{64}", artifact), "build artifact identity")
    results = {}
    seen = set()
    for version in sorted(SELECTED):
        folder = captures / f"thermal-adapters-ubuntu-{version}"
        expected = obj(folder / "runner.json")
        evidence = folder / "observations"
        ids = identify(obj(evidence / "comparison.json"), expected, version, source, artifact)
        frames = {}
        for case in SCENARIOS:
            root = evidence / case
            raw = read(root / "direct-stdout.ndjson").decode("utf-8")
            reported = [loads(line) for line in raw.splitlines()]
            verify_oracle(reported, case)
            stream, execution = parse_sse(read(root / "live-stdout.sse"), case, source, artifact)
            require(reported == stream and execution == ids[case] and execution not in seen,
                    "cross-adapter frames or execution identity discrepancy")
            seen.add(execution)
            frames[case] = reported
        results[version] = {"runner": expected, "frames": frames}
    first, second = [results[key]["frames"] for key in sorted(SELECTED)]
    require(first == second, "Ubuntu configurations differ in logical outputs")
    return {"schema": 1, "source_commit": source, "artifact_sha256": artifact, "runners": results,
            "result": "TWO_UBUNTU_RELEASES_EXACT_ADAPTER_AND_LOGICAL_MATCH", "logical_frames_per_path_per_host": 20,
            "portable_scope": "static x86-64 host fixture; Linux direct and loopback observation only",
            "physical_execution": "NOT RUN", "production_admission": "OPEN", "independent_review": "OPEN"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    make = sub.add_parser("build")
    for arg in ("root", "binary", "evidence"):
        make.add_argument(arg, type=Path)
    observe = sub.add_parser("runner")
    observe.add_argument("version", choices=sorted(SELECTED))
    observe.add_argument("artifact", type=Path)
    observe.add_argument("source")
    observe.add_argument("binary", type=Path)
    both = sub.add_parser("compare")
    both.add_argument("captures", type=Path)
    both.add_argument("build", type=Path)
    both.add_argument("source")
    args = parser.parse_args()
    if args.mode == "build":
        result = build_provenance(args.root, args.binary, args.evidence)
    elif args.mode == "runner":
        result = host(args.version, args.artifact, args.source, args.binary)
    else:
        result = compare(args.captures, args.build, args.source)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
