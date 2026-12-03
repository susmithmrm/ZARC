# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Inventory selected tools in the host codec regression; not a confidence classification."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys


class InventoryError(ValueError):
    pass


def _digest(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def cache_paths(text):
    """Use CMake-resolved tools rather than the shell's assumed compiler."""
    paths = {}
    relevant = {"CMAKE_C_COMPILER", "CMAKE_MAKE_PROGRAM", "_Python3_EXECUTABLE"}
    for line in text.splitlines():
        if line.startswith(("#", "//")):
            continue
        match = re.fullmatch(r"([^:]+):[A-Z]+=(.*)", line)
        if match and match[1] in relevant:
            key, value = match.groups()
            if key in paths or not Path(value).is_absolute():
                raise InventoryError(f"missing, ambiguous or relative CMake tool path: {key}")
            paths[key] = value
    if paths.keys() != relevant:
        raise InventoryError("incomplete CMake tool identity")
    return paths


def same_executable(configured, selected):
    if not selected or Path(configured).resolve() != Path(selected).resolve():
        raise InventoryError("CMake selected a different compiler")


def tool_record(command, role):
    path = shutil.which(command)
    if path is None:
        raise InventoryError(f"unavailable tool: {command}")
    resolved = Path(path).resolve(strict=True)
    identity = _digest(resolved)
    run = subprocess.run([path, "--version"], check=True, capture_output=True, text=True, timeout=10)
    messages = run.stdout.strip() or run.stderr.strip()
    if not messages or len(messages) > 32768 or _digest(resolved) != identity:
        raise InventoryError(f"missing, oversized or changed tool identity: {command}")
    return {"role": role, "invoked_path": path, "resolved_path": str(resolved),
            "version_banner": messages.splitlines()[0], "sha256": identity}


def capture(cache, compiler):
    raw = cache.read_text()
    paths = cache_paths(raw)
    same_executable(paths["CMAKE_C_COMPILER"], shutil.which(compiler))
    source = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    if re.fullmatch(r"[a-f0-9]{40}", source) is None:
        raise InventoryError("invalid checkout identity")
    tools = {
        "compiler": tool_record(paths["CMAKE_C_COMPILER"], "Compile and link the selected portable host codec"),
        "build_executor": tool_record(paths["CMAKE_MAKE_PROGRAM"], "Execute the CMake-generated build commands"),
        "cmake": tool_record("cmake", "Configure the host build and select its inputs"),
        "ctest": tool_record("ctest", "Select and report the host codec regression"),
        "python_configuration_input": tool_record(paths["_Python3_EXECUTABLE"], "Interpreter resolved in the host configuration"),
        "inventory_python": tool_record(sys.executable, "Generate this tool evidence record"),
        "git": tool_record("git", "Identify the tested checkout"),
    }
    return {
        "schema": 1,
        "scope": "host-observation-codec-contract",
        "source_checkout": source,
        "cache_sha256": _digest(cache),
        "ci_run_id": os.environ.get("GITHUB_RUN_ID"),
        "ci_run_attempt": os.environ.get("GITHUB_RUN_ATTEMPT"),
        "tools": tools,
        "qualification_asserted": False,
        "confidence_classification": "OPEN",
        "independent_review": "OPEN",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("compiler", choices=("gcc", "clang"))
    args = parser.parse_args()
    try:
        result = capture(args.cache, args.compiler)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.exit(2, f"tool inventory refused: {exc}\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
