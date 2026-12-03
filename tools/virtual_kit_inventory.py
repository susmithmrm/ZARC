# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Inventory evidenced logical channels and measured host footprint, not physical kit claims."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import shutil
import subprocess
import time

from lab_recording import CHANNELS, SCENARIOS, PROVIDER, NATIVE_PROVIDER, load, require, save
from reference_lab import run, verify_oracle

KINDS = {
    "generation": "TRACE_METADATA",
    "now_ms": "LOGICAL_TIME",
    "sequence": "SYNTHETIC_STIMULUS_METADATA",
    "measured_ms": "SYNTHETIC_STIMULUS_METADATA",
    "temperature_mc": "SYNTHETIC_STIMULUS",
    "input_quality": "SYNTHETIC_STIMULUS",
    "simulated_demand_permille": "SIMULATED_EXPERIMENT_OUTPUT",
    "fault": "LOGICAL_OUTPUT",
}


def shell(*args):
    return subprocess.check_output(args, timeout=60, text=True)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def inventory(records, expected_commit):
    require(set(records) == set(SCENARIOS) and KINDS.keys() == CHANNELS.keys(), "fixture scope")
    identities = set()
    observed = {channel: set() for channel in CHANNELS}
    for scenario, record in records.items():
        require(record["source_commit"] == expected_commit and record["scenario"] == scenario,
                "mixed recording revision or scenario")
        verify_oracle(record["frames"], scenario)
        identities.add((record["provider"], record["binary_sha256"]))
        names = set.intersection(*(set(frame) for frame in record["frames"]))
        require(names == CHANNELS.keys(), "missing configured signal")
        for field in names:
            observed[field].add(scenario)
    require(len(identities) == 1, "mixed recorder provider or binary")
    provider, binary = identities.pop()
    return provider, binary, observed


def inspect(native, host, commit):
    hp, hb, ha = inventory(host, commit)
    require(hp == PROVIDER, "actual C host provider required")
    variants = [hp]
    result = {"host": {"provider": hp, "recorder_sha256": hb}}
    if native is not None:
        np, nb, na = inventory(native, commit)
        require(np == NATIVE_PROVIDER and all(host[s]["frames"] == native[s]["frames"] for s in SCENARIOS),
                "native_sim scope or actual logical trace disagreement")
        upstream = {tuple(sorted(record["provider_details"].items())) for record in native.values()}
        require(len(upstream) == 1, "mixed Zephyr native_sim upstream identity")
        result["native_sim"] = {"provider": np, "recorder_sha256": nb,
                                "provider_details": dict(upstream.pop())}
        require(ha == na, "provider signal coverage disagreement")
        variants.append(np)
    channels = [{"id": "thermal-reference." + channel, "unit": unit, "encoding": encoding,
                 "semantic_role": KINDS[channel], "observed_scenarios": sorted(ha[channel]),
                 "virtual_providers": variants, "physically_exercised": False}
                for channel, (unit, encoding) in sorted(CHANNELS.items())]
    return {"providers": result, "channel_contracts": channels, "unique_logical_contracts": len(channels),
            "physically_exercised_contracts": 0, "required_representative_contracts": 50,
            "shortfall_even_if_all_current_logical_contracts_qualify": max(0, 50 - len(channels))}


def elapsed_ms(start):
    return (time.perf_counter_ns() - start) // 1_000_000


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native-inputs", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir()
    build = args.output.resolve() / "scratch-build"
    compiler = shutil.which("cc")
    require(compiler is not None, "host C compiler")
    commit = shell("git", "rev-parse", "HEAD").strip()
    require(not shell("git", "status", "--porcelain", "--untracked-files=no"), "tracked checkout is not clean")
    start = time.perf_counter_ns()
    configure = shell("cmake", "-S", ".", "-B", str(build), "-DBUILD_TESTING=OFF",
                      "-DCMAKE_BUILD_TYPE=Release", "-DCMAKE_C_COMPILER=" + compiler)
    compile_log = shell("cmake", "--build", str(build), "--target", "zarc_record")
    build_ms = elapsed_ms(start)
    binary = build / "zarc_record"
    start = time.perf_counter_ns()
    host = {s: run(binary, s) for s in SCENARIOS}
    replay_ms = elapsed_ms(start)
    size_raw = shell("size", "-B", str(binary))
    size = size_raw.splitlines()[-1].split()
    require(len(size) >= 6 and all(item.isdigit() for item in size[:3]), "host GNU size format")
    native = {s: load(args.native_inputs / (s + ".json")) for s in SCENARIOS} if args.native_inputs else None
    data = inspect(native, host, commit)
    for scenario, record in host.items():
        save(record, args.output / ("host-" + scenario + ".json"))
        if native is not None:
            save(native[scenario], args.output / ("native-sim-" + scenario + ".json"))
    (args.output / "host-build.log").write_text(configure + compile_log + size_raw, encoding="utf-8")
    data.update(schema=1, source_commit=commit, fixture_scope="SOFTWARE_ONLY",
                bench_parts={"physical_parts": [], "wiring": "NONE_SOFTWARE_ONLY",
                             "software": {"platform": platform.platform(),
                                          "python": platform.python_version(),
                                          "compiler": shell(compiler, "--version").splitlines()[0],
                                          "compiler_sha256": sha(Path(compiler)),
                                          "cmake": shell("cmake", "--version").splitlines()[0],
                                          "size_tool": shell("size", "--version").splitlines()[0]}},
                host_measurements={"linked_file_bytes": binary.stat().st_size,
                                   "gnu_size_sections_bytes": dict(zip(("text", "data", "bss"), map(int, size[:3]))),
                                   "configure_and_build_wall_ms": build_ms, "four_replays_wall_ms": replay_ms},
                physical_footprint="NOT RUN", physical_wiring="NOT APPLICABLE TO VIRTUAL FIXTURE",
                manual_integration_effort="NOT MEASURED", independent_reproduction="OPEN",
                low_voltage_kit_approval="OPEN", qualification_asserted=False)
    require(sha(binary) == data["providers"]["host"]["recorder_sha256"], "changed host binary")
    shutil.rmtree(build)
    with (args.output / "virtual-kit-inventory.json").open("x", encoding="utf-8") as out:
        json.dump(data, out, sort_keys=True, indent=2)
        out.write("\n")


if __name__ == "__main__":
    main()
