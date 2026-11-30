# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""SWE.2 native simulator link/storage inventory; never execute archived binaries."""
import argparse
import re
import subprocess
import tempfile
from pathlib import Path, PurePosixPath

from evidence_io import atomic_write, checked_output, dumps, load as load_json, read_bytes
from swe2_native_evidence import indexed, inspect, inspect_source, read_settings, report, require, safe_path, verified_snapshot
from wp01_graph import canonical

ROOT = Path(__file__).resolve().parents[1]
PRIOR_BUILD = "7451942ecb1acea77321b9c547957e5da2a97547"
QUEUE_DEPTHS = {"commands": 2, "replies": 2, "lab_queue": 2, "zarc_observations": 4}
# Exact, source-reviewed representative names; not a claim of full link coverage.
FUNCTIONS = ("zarc_runtime_init", "zarc_runtime_step_batch", "zarc_runtime_dispatch",
             "zarc_profile_provider_start", "zarc_profile_provider_sample",
             "zarc_native_pm_open", "zarc_native_observation_publish",
             "zarc_power_init", "zarc_profile_ipc_open", "zarc_profile_ipc_exchange",
             "zarc_profile_ipc_close", "zarc_native_ipc_open", "zarc_native_ipc_send")
IPC_SYMBOLS = tuple(x for x in FUNCTIONS if "_ipc_" in x)
CONTEXT_CANDIDATES = re.compile(
    r"^(?:worker(?:_stack)?|z_main_stack|z_idle_stack(?:s)?|z_interrupt_stack(?:s)?|"
    r"sys_work_q(?:_stack)?|system_work_q(?:_stack)?|z_system_work_q(?:_stack)?|"
    r"main_thread|z_main_thread|z_idle_threads?)(?:\.[0-9]+)?$")


def parse_nm(raw):
    records = {}
    for line in raw.splitlines():
        fields = line.split()
        if len(fields) != 4:
            continue
        addr, size, kind, name = fields
        if not re.fullmatch(r"[0-9a-fA-F]+", addr) or not re.fullmatch(r"[0-9a-fA-F]+", size):
            continue
        records.setdefault(name, []).append({"bytes": int(size, 16), "kind": kind})
    return records


def queue_record(symbols, name, depth):
    # Zephyr K_MSGQ_DEFINE uses _k_fifo_buf_<name>; permit numeric compiler suffix
    # but never guess storage from the queue object itself or neighboring addresses.
    objects = symbols.get(name, [])
    storage = [(key, item) for key, entries in symbols.items()
               if re.fullmatch(re.escape("_k_fifo_buf_" + name) + r"(?:\.[0-9]+)?", key)
               for item in entries]
    capacity = None
    if len(storage) == 1 and storage[0][1]["bytes"] > 0 and storage[0][1]["bytes"] % depth == 0:
        capacity = {"storage_symbol": storage[0][0], "storage_bytes": storage[0][1]["bytes"],
                    "source_declared_slots": depth, "derived_bytes_per_slot": storage[0][1]["bytes"] // depth}
    return {"queue": name, "objects": objects,
            "storage_candidates": [{"symbol": key, **value} for key, value in storage],
            "storage": capacity, "high_water": "NOT_MEASURED",
            "disposition": "STATIC_STORAGE_IDENTIFIED" if capacity is not None else "UNRESOLVED"}


def profile_inventory(profile, symbols):
    depths = dict(QUEUE_DEPTHS)
    if profile == "integrated":
        depths["ipc_queue"] = 2
    functions = {name: symbols.get(name, []) for name in FUNCTIONS}
    ipc = [name for name in IPC_SYMBOLS if functions[name]]
    # Only selected exact symbols. Absence is not proof every disabled feature's
    # code/data is absent (inlining, optimization and other libraries matter).
    status = ("SELECTED_SYMBOLS_PRESENT" if ipc else "NO_SELECTED_IPC_SYMBOLS")
    if (profile == "integrated" and not ipc) or (profile != "integrated" and ipc):
        status = "REVIEW_MISMATCH"
    return {"profile": profile, "linked_representatives": functions,
            "ipc_symbol_review": status,
            "queues": [queue_record(symbols, name, depth) for name, depth in depths.items()],
            "native_context_symbol_candidates": [
                {"symbol": key, "records": value} for key, value in sorted(symbols.items())
                if CONTEXT_CANDIDATES.fullmatch(key)],
            "runtime_contexts": "UNRESOLVED_NOT_A_RUNTIME_THREAD_INVENTORY"}


def analyze(root, archive, expected_commit):
    verified = report(root, archive, expected_commit)
    provenance = load_json(archive / "native-build-evidence.json")
    artifacts = indexed(provenance["build_artifacts"])
    sources = indexed(provenance["source"])
    # Reconcile all portable/runtime/config sources from the reviewed prior
    # build against its exact checkout source bytes. The comparison is scoped.
    relevant = [name for name in sources if name.startswith(
        ("src/", "include/", "platform/zephyr/", "config/targets/"))]
    require(bool(relevant), "missing source scope")
    for name in relevant:
        require(inspect_source(root, sources[name]) == "HASH_MATCH",
                "source changed: " + name)
    results = []
    for row in verified["profiles"]:
        profile = row["profile"]
        require(row["configuration"] == "SUPPLIED_RESOLVED_FEATURES_MATCH",
                "unreconciled profile: " + profile)
        matches = []
        for name in artifacts:
            if PurePosixPath(name).name == ".config":
                cfg = safe_path(archive, name)
                if cfg.is_file() and read_settings(read_bytes(cfg)).get(
                        "CONFIG_ZARC_REFERENCE_PROFILE") == '"' + profile + '"':
                    matches.append(name)
        require(len(matches) == 1, "ambiguous profile config")
        cfg = PurePosixPath(matches[0])
        name = (cfg.parent / "zephyr.elf").as_posix()
        require(name in artifacts, "ELF missing from provenance for " + profile)
        with tempfile.TemporaryDirectory(prefix="zarc-elf-") as temp:
            elf = verified_snapshot(archive, artifacts[name], temp)
            symbols = parse_nm(checked_output(
                ["nm", "-S", "--defined-only", "--radix=x", str(elf)], text=True))
            require(bool(symbols), "no sized ELF symbols")
            item = profile_inventory(profile, symbols)
            item["elf"] = artifacts[name]
            item["elf_sections"] = checked_output(["size", "-A", str(elf)], text=True)
        results.append(item)
    return {"status": "NATIVE_LINK_STORAGE_EVIDENCE_NOT_ADMITTED",
            "evidence_commit": expected_commit, "source_hash_count": len(relevant),
            "profiles": results,
            "limitations": ["Representative linked symbols only; not full compiled dependency or ownership graph.",
                            "Native host ELF storage is not physical MCU RAM/flash.",
                            "Queue storage is capacity, not measured occupancy.",
                            "Thread/IRQ/callback inventory and execution bounds require runtime and source review.",
                            "No approved applicability or requirement acceptance."]}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--archive", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--expected-commit", default=PRIOR_BUILD)
    p.add_argument("--source-root", type=Path, default=ROOT,
                   help="checkout of the exact evidence commit")
    a = p.parse_args()
    try:
        require(re.fullmatch(r"[0-9a-f]{40}", a.expected_commit) is not None, "invalid commit")
        result = analyze(a.source_root.resolve(), a.archive, a.expected_commit)
        atomic_write(a.out, canonical(result))
        print(dumps({"status": result["status"], "commit": result["evidence_commit"],
                     "source_hash_count": result["source_hash_count"],
                     "profiles": [{"profile": x["profile"], "ipc": x["ipc_symbol_review"],
                                   "queues": {q["queue"]: q["storage"] for q in x["queues"]},
                                   "context_symbols": [c["symbol"] for c in x["native_context_symbol_candidates"]]}
                                  for x in result["profiles"]]}, sort_keys=True))
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as error:
        p.exit(1, "Rejected: " + str(error) + "\n")


if __name__ == "__main__":
    main()
