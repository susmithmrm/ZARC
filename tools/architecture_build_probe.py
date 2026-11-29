# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Collect actual companion build inventory, not a runtime or timing verdict."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path


def artifact(root, p):
    return {"path": p.relative_to(root).as_posix(),
            "bytes": p.stat().st_size,
            "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}


def capture(root):
    configs = []
    for p in root.rglob(".config"):
        if 'CONFIG_ZARC_REFERENCE_PROFILE="companion"' in p.read_text(encoding="utf-8"):
            configs.append(p)
    if len(configs) != 1:
        raise ValueError(f"expected one resolved companion build, found {len(configs)}")
    cfg = configs[0]
    folder = cfg.parent
    required = [cfg, folder / "zephyr.dts", folder / "zephyr.map", folder / "zephyr.elf"]
    if not all(p.is_file() for p in required):
        raise ValueError("companion build artifacts incomplete")
    elf = required[-1]
    config = cfg.read_text(encoding="utf-8")
    settings = dict(re.findall(r"(?m)^(CONFIG_[A-Z0-9_]+)=(.*)$", config))
    symbols = subprocess.check_output(["nm", "-S", "--defined-only", str(elf)], text=True)
    wanted = ("commands", "replies", "lab_queue", "zarc_observations", "worker_stack")
    found = {}
    for line in symbols.splitlines():
        fields = line.split()
        if len(fields) == 4 and fields[3] in wanted:
            found.setdefault(fields[3], []).append(int(fields[1], 16))
    return {
        "schema": 1,
        "status": "BUILD_INVENTORY_ONLY_NOT_ADMITTED",
        "commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "artifacts": [artifact(root, p) for p in required],
        "resolved_settings": {k: settings.get(k) for k in (
            "CONFIG_ZARC_REFERENCE_PROFILE", "CONFIG_MAIN_STACK_SIZE",
            "CONFIG_MAIN_THREAD_PRIORITY", "CONFIG_ZBUS", "CONFIG_PM_DEVICE_RUNTIME",
            "CONFIG_NVS", "CONFIG_SMP", "CONFIG_SYSTEM_WORKQUEUE_STACK_SIZE",
            "CONFIG_SYSTEM_WORKQUEUE_PRIORITY", "CONFIG_ISR_STACK_SIZE",
            "CONFIG_IDLE_STACK_SIZE", "CONFIG_NUM_PREEMPT_PRIORITIES")},
        "elf_symbols": found,
        "unresolved_symbols": [name for name in wanted if name not in found],
        "elf_sections": subprocess.check_output(["size", "-A", str(elf)], text=True),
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
    record = capture(args.build.resolve())
    args.out.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": record["status"], "resolved_settings": record["resolved_settings"],
                      "elf_symbols": record["elf_symbols"], "unresolved_symbols": record["unresolved_symbols"]}))


if __name__ == "__main__":
    main()
