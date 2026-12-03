# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Build two separately staged public supplier samples against the same C core archive."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
FLAGS = ("-std=c17", "-Wall", "-Wextra", "-Wpedantic", "-Werror", "-Iinclude")
CASES = {
    "alpha": {"marker": "ZARC_PUBLIC_ALPHA_MARKER_2026", "demand": [0, 1000, 1000, 0]},
    "bravo": {"marker": "ZARC_PUBLIC_BRAVO_MARKER_2026", "demand": [0, 0, 1000, 0]},
}
COMMON = ("include/zarc/control.h", "src/control.c", "LICENSE")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def command(argv, cwd):
    return subprocess.run(argv, cwd=cwd, check=True, stdout=subprocess.PIPE,
                          text=True, timeout=30).stdout


def check_variant(case, stdout, executable):
    declared = CASES[case]
    lines = stdout.splitlines()
    if lines != [declared["marker"], *map(str, declared["demand"])]:
        raise ValueError(f"{case}: actual application identity or demand differs")
    if declared["marker"].encode() not in executable:
        raise ValueError(f"{case}: expected marker missing in binary")
    for other in CASES.keys() - {case}:
        marker = CASES[other]["marker"]
        if marker.encode() in executable or marker in stdout:
            raise ValueError(f"{case}: unrelated marker present")


def copy_input(path, dest):
    target = dest / path
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / path, target)
    return sha(target.read_bytes())


def execute():
    if command(["git", "status", "--porcelain", "--untracked-files=no"], ROOT):
        raise ValueError("evidence requires a clean tracked checkout")
    cc, ar = os.environ.get("CC", "cc"), os.environ.get("AR", "ar")
    # Keep one plain core build and one common harness identity, not two forks.
    with tempfile.TemporaryDirectory() as work:
        parent = Path(work)
        core = parent / "core"
        core.mkdir()
        common = {path: copy_input(path, core) for path in COMMON}
        command([cc, *FLAGS, "-c", "src/control.c", "-o", "control.o"], core)
        command([ar, "rcs", "libzarc_control.a", "control.o"], core)
        archive = core / "libzarc_control.a"
        archive_sha = sha(archive.read_bytes())
        harness = "tests/supplier_variant_app.c"
        variants = {}
        for case in CASES:
            stage = parent / case
            stage.mkdir()
            separately_staged = (
                harness, "include/zarc/control.h", "LICENSE",
                f"lab/supplier-variants/{case}/application.c",
            )
            inputs = {path: copy_input(path, stage) for path in separately_staged}
            shutil.copyfile(archive, stage / archive.name)
            if sha((stage / archive.name).read_bytes()) != archive_sha:
                raise ValueError("core archive identity drift")
            expected = set(separately_staged) | {archive.name}
            present = {p.relative_to(stage).as_posix() for p in stage.rglob("*") if p.is_file()}
            if present != expected:
                raise ValueError("unexpected staged application input")
            command([cc, *FLAGS, harness, separately_staged[-1], archive.name,
                     "-o", "supplier_variant"], stage)
            executable = stage / "supplier_variant"
            output = command([str(executable)], stage)
            binary = executable.read_bytes()
            check_variant(case, output, binary)
            variants[case] = {"staged_inputs": inputs, "core_archive_sha256": archive_sha,
                              "binary_sha256": sha(binary), "stdout": output,
                              "unrelated_literal_marker_absent": True}
        if variants["alpha"]["binary_sha256"] == variants["bravo"]["binary_sha256"]:
            raise ValueError("distinct variant executables expected")
        if sha(archive.read_bytes()) != archive_sha:
            raise ValueError("common core was modified during integration")
    return {"scope": "public-synthetic-host-supplier-variants", "checkout": command(["git", "rev-parse", "HEAD"], ROOT).strip(),
            "compiler": command([cc, "--version"], ROOT).splitlines()[0],
            "common_core_inputs": common, "common_core_archive_sha256": archive_sha,
            "license_boundary": "Original public core and synthetic samples under MIT; no third-party application source staged; external host toolchain applies.",
            "variants": variants, "independent_integration": "OPEN", "customer_acceptance": "OPEN"}


if __name__ == "__main__":
    print(json.dumps(execute(), indent=2, sort_keys=True))
