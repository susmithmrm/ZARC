# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Compile and compare matched host thermal builds with optional binary profiling trace."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import resource
import subprocess
from statistics import median
import tempfile
import time

from reference_lab import EXPECTED

ROOT = Path(__file__).resolve().parents[1]
FLAGS = ("-std=c17", "-O2", "-Wall", "-Wextra", "-Wpedantic", "-Werror",
         "-Iinclude", "-Iexamples/thermal")
C_FILES = ("src/control.c", "experiments/trace-cost/thermal_trace_cost.c")
SOURCE_FILES = (*C_FILES, "include/zarc/control.h", "examples/thermal/reference_scenario.h",
                "tools/reference_lab.py", "tools/thermal_trace_cost.py")
LOOPS = 1000


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def source_identity():
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, timeout=5).strip()
    require(not subprocess.check_output(["git", "status", "--porcelain", "--untracked-files=no"],
                                        cwd=ROOT, timeout=5), "tracked source modifications")
    return revision, {p: sha((ROOT / p).read_bytes()) for p in SOURCE_FILES}


def oracle():
    one_loop = bytearray()
    for s, name in enumerate(("nominal", "stale", "invalid", "duplicate")):
        demand, faults = EXPECTED[name]
        for i, (d, fault) in enumerate(zip(demand, faults, strict=True)):
            one_loop.extend((s, i, d & 255, d >> 8, fault))
    trace = bytes(one_loop) * LOOPS
    checksum = 14695981039346656037
    for byte in trace:
        checksum = ((checksum ^ byte) * 1099511628211) & ((1 << 64) - 1)
    return f"{len(trace) // 5} {checksum:016x}\n".encode(), trace


def elf_sizes(binary):
    rows = subprocess.check_output(["size", "-B", str(binary)], text=True, timeout=5).splitlines()
    require(len(rows) == 2 and rows[0].split()[:3] == ["text", "data", "bss"], "GNU size output")
    parts = rows[1].split()
    require(len(parts) >= 6 and all(v.isdecimal() for v in parts[:4]), "section sizes")
    text, data, bss, total = map(int, parts[:4])
    require(text + data + bss == total, "section total mismatch")
    return dict(text_bytes=text, data_bytes=data, bss_bytes=bss, file_bytes=binary.stat().st_size)


def cpu_ns():
    stats = resource.getrusage(resource.RUSAGE_CHILDREN)
    return round((stats.ru_utime + stats.ru_stime) * 10**9)


def sample(binary, output, trace):
    cpu_before = cpu_ns()
    wall_start = time.perf_counter_ns()
    run = subprocess.run([str(binary)], capture_output=True, timeout=5, check=True)
    wall_ns = time.perf_counter_ns() - wall_start
    cpu_delta = cpu_ns() - cpu_before
    require(wall_ns > 0 and cpu_delta >= 0, "monotonic measurement")
    require(run.stdout == output and run.stderr == trace, "functional or trace oracle mismatch")
    return dict(wall_ns=wall_ns, child_cpu_ns=cpu_delta,
                trace_bytes=len(trace), trace_bytes_per_wall_second=len(trace) * 10**9 // wall_ns)


def measure(pairs=12):
    require(type(pairs) is int and 2 <= pairs <= 30, "bounded pair count")
    revision, sources = source_identity()
    output, trace = oracle()
    compiler = subprocess.check_output(["gcc", "--version"], text=True, timeout=5).splitlines()[0]
    with tempfile.TemporaryDirectory() as work:
        binaries = {k: Path(work) / k for k in ("off", "on")}
        for mode, binary in binaries.items():
            subprocess.run(["gcc", *FLAGS, f"-DZARC_TRACE_COST_ENABLED={int(mode == 'on')}",
                            *C_FILES, "-o", str(binary)], cwd=ROOT, timeout=30, check=True)
        hashes = {k: sha(p.read_bytes()) for k, p in binaries.items()}
        require(hashes["on"] != hashes["off"], "trace variants must be distinct")
        sizes = {k: elf_sizes(p) for k, p in binaries.items()}
        expected = {"off": b"", "on": trace}
        for k in binaries:
            sample(binaries[k], output, expected[k])  # warmup, excluded
        rows = []
        for i in range(pairs):
            order = ("off", "on") if i % 2 == 0 else ("on", "off")
            rows.append({"pair": i, "order": order,
                         **{k: sample(binaries[k], output, expected[k]) for k in order}})
        require(hashes == {k: sha(p.read_bytes()) for k, p in binaries.items()}, "binary changed")
    require((revision, sources) == source_identity(), "source identity changed")
    deltas = {}
    for key in ("wall_ns", "child_cpu_ns"):
        values = [r["on"][key] - r["off"][key] for r in rows]
        deltas[key] = {"min": min(values), "median": median(values), "max": max(values)}
    return {"schema": 1, "profile": "linux-gcc-host-thermal-trace", "source_commit": revision,
            "source_sha256": sources, "compiler": compiler, "common_gcc_flags": FLAGS,
            "platform": platform.platform(), "binary_sha256": hashes, "gnu_size": sizes,
            "gnu_size_on_minus_off": {k: v - sizes["off"][k] for k, v in sizes["on"].items()},
            "functional_summary": output.decode().strip(), "trace_sha256": sha(trace),
            "trace_on_bytes": len(trace), "trace_off_bytes": 0, "raw_paired_samples": rows,
            "on_minus_off_sample_deltas": deltas,
            "unmeasured": ["target RAM/flash", "stack and heap", "WCET", "trace link bandwidth", "power"],
            "qualification_asserted": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pairs", type=int, default=12)
    args = parser.parse_args()
    try:
        print(json.dumps(measure(args.pairs), sort_keys=True, indent=2))
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        parser.exit(2, str(error) + "\n")


if __name__ == "__main__":
    main()
