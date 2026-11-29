"""Collect actual companion build inventory, not a runtime or timing verdict."""
import argparse
import hashlib
import re
import tempfile
from pathlib import Path

from evidence_io import atomic_write, checked_output, dumps, read_bytes_confined
from swe2_native_evidence import read_settings, verified_snapshot

ROOT = Path(__file__).resolve().parents[1]


def artifact(root, path, raw):
    return {"path": path.relative_to(root).as_posix(),
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest()}


def capture(root, build_dir):
    root = root.resolve()
    build_dir = build_dir.resolve()
    if not build_dir.is_relative_to(root) or not build_dir.is_dir():
        raise ValueError("build directory must be inside the checkout")
    configs = []
    for candidate in build_dir.rglob(".config"):
        path = candidate.resolve()
        if not path.is_relative_to(build_dir):
            raise ValueError("config escapes confined root")
        raw = read_bytes_confined(build_dir, candidate)
        if read_settings(raw).get("CONFIG_ZARC_REFERENCE_PROFILE") == '"companion"':
            configs.append((path, raw))
    if len(configs) != 1:
        raise ValueError(f"expected one resolved companion build, found {len(configs)}")
    cfg, config_raw = configs[0]
    folder = cfg.parent
    records = []
    with tempfile.TemporaryDirectory(prefix="zarc-companion-") as temp:
        for name in (".config", "zephyr.dts", "zephyr.map", "zephyr.elf"):
            path = folder / name
            raw = read_bytes_confined(build_dir, path)
            snapshot_record = {"path": path.relative_to(build_dir).as_posix(),
                               "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
            records.append(artifact(root, path, raw))
            verified_snapshot(build_dir, snapshot_record, temp, name)
        elf = Path(temp) / "zephyr.elf"
        symbols = checked_output(["nm", "-S", "--defined-only", str(elf)], text=True)
        wanted = ("commands", "replies", "lab_queue", "zarc_observations", "worker_stack")
        found = {}
        for line in symbols.splitlines():
            fields = line.split()
            if len(fields) == 4 and fields[3] in wanted:
                found.setdefault(fields[3], []).append(int(fields[1], 16))
        sections = checked_output(["size", "-A", str(elf)], text=True)
    commit = checked_output(
        ["git", "-C", str(root), "rev-parse", "--verify", "HEAD^{commit}"], text=True).strip()
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("invalid checkout commit identity")
    return {
        "schema": 1,
        "status": "BUILD_INVENTORY_ONLY_NOT_ADMITTED",
        "commit": commit,
        "artifacts": records,
        "resolved_settings": {key: read_settings(config_raw).get(key) for key in (
            "CONFIG_ZARC_REFERENCE_PROFILE", "CONFIG_MAIN_STACK_SIZE",
            "CONFIG_MAIN_THREAD_PRIORITY", "CONFIG_ZBUS", "CONFIG_PM_DEVICE_RUNTIME",
            "CONFIG_NVS", "CONFIG_SMP", "CONFIG_SYSTEM_WORKQUEUE_STACK_SIZE",
            "CONFIG_SYSTEM_WORKQUEUE_PRIORITY", "CONFIG_ISR_STACK_SIZE",
            "CONFIG_IDLE_STACK_SIZE", "CONFIG_NUM_PREEMPT_PRIORITIES")},
        "elf_symbols": found,
        "unresolved_symbols": [name for name in wanted if name not in found],
        "elf_sections": sections,
        "limitations": [
            "Native simulator host ELF sections are not physical MCU RAM/flash accounting.",
            "Symbol sizes are object sizes, not queue payload totals or high-water measurements.",
            "Actual runnable execution, IRQ interference, WCET, energy, physical and product budgets remain open.",
        ],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    record = capture(ROOT, args.build.resolve())
    atomic_write(args.out, dumps(record, indent=2) + "\n")
    print(dumps({"status": record["status"], "resolved_settings": record["resolved_settings"],
                 "elf_symbols": record["elf_symbols"],
                 "unresolved_symbols": record["unresolved_symbols"]}))


if __name__ == "__main__":
    main()
