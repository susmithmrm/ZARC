# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Audit one actual minimal Zephyr native compile and link, not policy approval."""
import argparse
import hashlib
import json
from pathlib import Path
import re

PIN = "413b789deb391d3a37d06b463288a5fe765ee57e"
APP = {"ports/zephyr/main.c", "src/control.c"}
REQUIRED_SYMBOLS = {"zarc_thermal_init", "zarc_thermal_step", "z_impl_k_sleep"}
FREERTOS = re.compile(
    r"freertos|\b(?:xTaskCreate(?:Static)?|vTaskStartScheduler|xQueueGenericSend|pvPortMalloc)\b",
    re.IGNORECASE,
)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path, limit=32 * 1024 * 1024):
    require(0 < path.stat().st_size <= limit, f"missing or oversized input: {path.name}")
    return path.read_text(encoding="utf-8")


def compile_sources(rows, repo, build, zephyr):
    require(type(rows) is list and 0 < len(rows) <= 8192, "unexpected compile row count")
    app, upstream, generated = {}, {}, {}
    for row in rows:
        directory = Path(row["directory"]).resolve()
        source = (directory / row["file"]).resolve()
        require(directory.is_relative_to(build), "compile working directory escaped build")
        require(source.is_file(), f"missing compiled source: {source}")
        require(not FREERTOS.search(str(source)), f"FreeRTOS compile input: {source}")
        if source.is_relative_to(repo):
            rel = source.relative_to(repo).as_posix()
            require(rel in APP and rel not in app, f"unapproved or duplicate project compile source: {rel}")
            app[rel] = digest(source)
        elif source.is_relative_to(zephyr):
            upstream[source.relative_to(zephyr).as_posix()] = digest(source)
        elif source.is_relative_to(build):
            generated[source.relative_to(build).as_posix()] = digest(source)
        else:
            raise ValueError(f"unapproved third-party compile source: {source}")
    require(set(app) == APP and any(p.startswith("kernel/") for p in upstream),
            "missing minimal app or upstream kernel compile input")
    return {"project": app, "zephyr": upstream, "build_generated": generated}


def audit_link(config, map_text, elf_nm, runner_nm, target_inputs):
    selected = [s for s in config.splitlines() if re.fullmatch(r"CONFIG_[A-Z0-9_]+=[ym]", s)]
    require("CONFIG_PRINTK=y" in selected and "CONFIG_MULTITHREADING=y" in selected,
            "missing native effective configuration")
    require("app/libapp.a" in map_text and "kernel/libkernel.a" in map_text
            and "main.c.obj" in map_text and "control.c.obj" in map_text,
            "missing minimal app/kernel linker provenance")
    for label, content in (
        ("effective config", "\n".join(selected)), ("map", map_text),
        ("Zephyr ELF symbols", elf_nm), ("native runner symbols", runner_nm),
        ("Ninja link inputs", target_inputs),
    ):
        require(not FREERTOS.search(content), f"FreeRTOS present in {label}")
    require("libapp.a" in target_inputs and "libkernel.a" in target_inputs,
            "missing app or kernel Ninja link input")
    for label, content in (("Zephyr ELF", elf_nm), ("native runner", runner_nm)):
        symbols = {line.split()[-1] for line in content.splitlines() if line.split()}
        require(REQUIRED_SYMBOLS.issubset(symbols), f"missing required native symbols in {label}")
    return len(selected)


def capture(repo, build, zephyr, evidence):
    repo, build, zephyr, evidence = [Path(p).resolve() for p in (repo, build, zephyr, evidence)]
    require(read(evidence / "zephyr-commit.txt").strip() == PIN, "Zephyr revision is not the pinned SHA")
    source = read(evidence / "source.txt").strip()
    require(re.fullmatch(r"[a-f0-9]{40}", source), "missing ZARC source SHA")
    db = evidence / "compile_commands.json"
    sources = compile_sources(json.loads(read(db)), repo, build, zephyr)
    config, linker, elf_nm, runner_nm = [read(evidence / p) for p in (
        "native.config", "zephyr.map", "zephyr-nm.txt", "runner-nm.txt")]
    selected = audit_link(config, linker, elf_nm, runner_nm, read(evidence / "link-inputs.txt"))
    files = ("compile_commands.json", "native.config", "zephyr.map", "zephyr-nm.txt",
             "runner-nm.txt", "zephyr-frozen.yml", "compiler.txt", "link-inputs.txt",
             "binary-sha256.txt", "zarc-paths.txt")
    return {
        "result": "MINIMAL_ZEPHYR_CLOSURE_OBSERVED",
        "source_commit": source, "zephyr_commit": PIN, "board": "native_sim/native/64",
        "compiled_sources": sources, "selected_config_entries": selected,
        "required_linked_symbols": sorted(REQUIRED_SYMBOLS),
        "artifact_sha256": {p: digest(evidence / p) for p in files},
        "hosted_freertos": "NOT_COMPILED_OR_LINKED_IN_SCOPED_EVIDENCE",
        "independent_review": "OPEN", "physical_execution": "NOT RUN",
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("repo", "build", "zephyr", "evidence"):
        cli.add_argument(name, type=Path)
    args = cli.parse_args()
    print(json.dumps(capture(args.repo, args.build, args.zephyr, args.evidence),
                     indent=2, sort_keys=True))
