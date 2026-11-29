# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Compare reported native stack settings to candidate task declarations."""
import argparse
from pathlib import Path
from evidence_io import atomic_write
from target_manifest import validate
from wp01_graph import canonical, load_json

NATIVE_STACKS = {
    "system_workqueue": "CONFIG_SYSTEM_WORKQUEUE_STACK_SIZE",
    "interrupt": "CONFIG_ISR_STACK_SIZE",
    "idle": "CONFIG_IDLE_STACK_SIZE",
}


def integer(value, label):
    if isinstance(value, str) and value.isdecimal():
        value = int(value)
    if type(value) is not int or value <= 0:
        raise ValueError("unresolved/invalid size: " + label)
    return value


def compare(record, manifest):
    if record.get("kind") != "REVIEWED_CI_LOG_EXTRACT" or manifest.get("profile") != "companion":
        raise ValueError("unsupported evidence scope")
    inv = record["inventory"]
    settings = inv["resolved_settings"]
    if inv["status"] != "BUILD_INVENTORY_ONLY_NOT_ADMITTED" or settings.get(
            "CONFIG_ZARC_REFERENCE_PROFILE") != '"companion"':
        raise ValueError("wrong build context")
    validate(manifest)
    tasks = {t["name"]: t for t in manifest["tasks"]}
    main = integer(settings.get("CONFIG_MAIN_STACK_SIZE"), "main")
    worker_sizes = inv["elf_symbols"].get("worker_stack")
    if not isinstance(worker_sizes, list) or len(worker_sizes) != 1:
        raise ValueError("worker stack symbol not unique")
    worker = integer(worker_sizes[0], "worker")
    checks = {"controller_owner": main, "virtual_device": worker}
    mismatches = [name for name, size in checks.items() if tasks[name]["stack_bytes"] != size]
    extra = [{"context": name, "setting": setting,
              "reported_bytes": integer(settings.get(setting), setting),
              "allocation": "OPEN_NOT_IN_TWO_TASK_MANIFEST"}
             for name, setting in NATIVE_STACKS.items()]
    return {"status": "INCOMPLETE_INVENTORY_NOT_ADMITTED", "source": record["source"],
            "source_commit": record["commit"],
            "declared_application_stack_bytes": sum(tasks[name]["stack_bytes"] for name in checks),
            "reported_application_stack_bytes": sum(checks.values()),
            "application_stack_declaration_mismatches": mismatches,
            "additional_native_stack_settings": extra,
            "additional_configured_stack_bytes": sum(x["reported_bytes"] for x in extra),
            "queue_object_symbol_sizes": {k: v for k, v in inv["elf_symbols"].items() if k != "worker_stack"},
            "limitations": ["Not a physical RAM sum or actual runtime stack usage.",
                            "Queue object sizes do not establish storage or high water.",
                            "Callback, kernel, interrupt and timing/interference allocations remain unresolved."]}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("record", type=Path)
    p.add_argument("manifest", type=Path)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    try:
        result = compare(load_json(a.record), load_json(a.manifest))
        atomic_write(a.out, canonical(result))
    except (ValueError, TypeError, KeyError, OSError) as error:
        p.exit(1, "Rejected: " + str(error) + "\n")


if __name__ == "__main__":
    main()
