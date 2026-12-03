# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Build three Linux fixture placements around one portable controller object."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

from native_replay import parse_output
from reference_lab import ROOT

COMMON = ("-std=c17", "-O2", "-Wall", "-Wextra", "-Wpedantic", "-Werror", "-Iinclude", "-Iexamples/thermal")
APP = "examples/thermal/placement_fixture.c"
PLACEMENTS = ("standalone", "colocated", "split")


def need(ok, problem):
    if not ok:
        raise ValueError(problem)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, data):
    path.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def call(args, output, label, *, pass_fds=(), expected=0):
    command = [str(x) for x in args]
    result = subprocess.run(command, cwd=ROOT, pass_fds=pass_fds, capture_output=True, timeout=15)
    (output / (label + "-stdout.txt")).write_bytes(result.stdout)
    (output / (label + "-stderr.txt")).write_bytes(result.stderr)
    write(output / (label + "-command.json"), {"argv": command, "returncode": result.returncode})
    need(result.returncode == expected, label + ": unexpected process exit")
    return result.stdout.decode("utf-8"), result.stderr.decode("utf-8")


def observer():
    raw = sys.stdin.buffer.read(8193)
    need(0 < len(raw) <= 8192 and raw.endswith(b"\n"), "invalid observer stream")
    for line in raw.decode("ascii").splitlines():
        prefix, scenario, generation, demand, fault = line.split()
        need(prefix == "OBS" and scenario in ("nominal", "stale", "invalid", "duplicate")
             and generation in "0 1 2 3 4".split() and demand in ("0", "1000")
             and fault in ("0", "3", "7", "8"), "invalid observer row")
    sys.stdout.buffer.write(raw)


def split(binary, output, peer):
    read_end, sender = os.pipe()
    child = None
    try:
        if peer:
            child = subprocess.Popen([sys.executable, __file__, "--observe"],
                                     stdin=read_end, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        os.close(read_end)
        read_end = None
        stdout, stderr = call([binary, sender], output, "controller", pass_fds=(sender,))
    finally:
        if read_end is not None:
            os.close(read_end)
        os.close(sender)
        if child is not None:
            try:
                received, error = child.communicate(timeout=5)
            except subprocess.TimeoutExpired:
                child.kill()
                child.communicate()
                raise
            (output / "observer-stdout.txt").write_bytes(received)
            (output / "observer-stderr.txt").write_bytes(error)
            need(child.returncode == 0 and not error, "observer process failed")
    need(not stderr, "controller should not emit stray observations")
    return stdout, received.decode("ascii") if peer else ""


def validate(stdout, observed, count, dropped):
    records = parse_output(stdout)
    wanted = f"PLACEMENT_OBSERVER accepted={count} dropped={dropped}"
    counters = [line for line in stdout.splitlines() if line.startswith("PLACEMENT_OBSERVER ")]
    need(counters == [wanted], "unexpected observation delivery accounting")
    lines = [f"OBS {case} {row['generation']} {row['simulated_demand_permille']} {row['fault']}"
             for case, frames in records.items() for row in frames]
    need(observed.splitlines() == (lines if count else []), "observer payload differs from local records")
    return records


def run(output):
    output = output.resolve()
    git = lambda *args: subprocess.check_output(["git", "-C", str(ROOT), *args], text=True, timeout=15).strip()
    need(not git("status", "--porcelain", "--untracked-files=no"), "tracked checkout is not clean")
    revision = git("rev-parse", "HEAD")
    output.mkdir()
    build = output / "build"
    build.mkdir()
    common = build / "controller.o"
    call(["cc", "--version"], build, "compiler")
    call(["cc", *COMMON, "-c", "src/control.c", "-o", common], build, "controller")
    common_hash = sha(common)
    binaries = {}
    for i, placement in enumerate(PLACEMENTS):
        binary = build / placement
        call(["cc", *COMMON, f"-DPLACEMENT={i}", APP, common, "-o", binary], build, placement)
        need(sha(common) == common_hash, "common controller object changed")
        binaries[placement] = binary
    call([binaries["split"]], build, "refuse-missing-placement-channel", expected=2)
    matrices = {}
    for case in (*PLACEMENTS, "split-peer-absent"):
        span = output / case
        span.mkdir()
        if case.startswith("split"):
            peer = case == "split"
            stdout, observed = split(binaries["split"], span, peer)
            count, dropped = (20, 0) if peer else (0, 20)
        else:
            stdout, observed = call([binaries[case]], span, "controller")
            count, dropped = (20, 0) if case == "colocated" else (0, 0)
        matrices[case] = validate(stdout, observed, count, dropped)
        write(span / "oracle-frames.json", matrices[case])
    need(all(x == matrices["standalone"] for x in matrices.values()), "placement alters controller output")
    result = {"schema": 1, "source_commit": revision, "portable_controller_object_sha256": common_hash,
              "source_sha256": {p: sha(ROOT / p) for p in (APP, "src/control.c", "include/zarc/control.h",
                                                           "examples/thermal/reference_scenario.h")},
              "binary_sha256": {k: sha(v) for k, v in binaries.items()},
              "placements": list(matrices), "identical_local_logical_frames_per_placement": 20,
              "observer": "no actuation or controller input", "peer_absence": "all 20 offers dropped without changing local outputs",
              "scope": "one Linux host, two actual processes for split observer",
              "physical_execution": "NOT RUN", "allocated_timing": "OPEN", "approval": "OPEN"}
    write(output / "comparison.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--observe", action="store_true")
    group.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.observe:
        observer()
    else:
        print(json.dumps(run(args.output), sort_keys=True))


if __name__ == "__main__":
    main()
