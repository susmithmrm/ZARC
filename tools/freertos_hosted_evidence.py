# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Build the pinned upstream POSIX scheduler and compare actual thermal output."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

from lab_recording import SCENARIOS, loads, require
from native_replay import parse_output
from reference_lab import ROOT, verify_oracle

FREERTOS = "dbf70559b27d39c1fdb68dfb9a32140b6a6777a0"
APP = "ports/freertos_hosted"
POSIX = "portable/ThirdParty/GCC/Posix"
SOURCES = ("tasks.c", "queue.c", "list.c", f"{POSIX}/port.c", f"{POSIX}/utils/wait_for_event.c")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, data):
    path.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def git(path, *args):
    return subprocess.check_output(["git", "-C", str(path), *args], text=True, timeout=15).strip()


def call(args, output, label, timeout=20):
    argv = [str(x) for x in args]
    process = subprocess.run(argv, cwd=ROOT, timeout=timeout, capture_output=True)
    (output / (label + "-stdout.txt")).write_bytes(process.stdout)
    (output / (label + "-stderr.txt")).write_bytes(process.stderr)
    write(output / (label + "-command.json"), {"argv": argv, "returncode": process.returncode})
    require(process.returncode == 0, label + ": process failed")
    return process.stdout.decode("utf-8")


def compare(provider, output):
    provider, output = provider.resolve(), output.resolve()
    require(git(provider, "rev-parse", "HEAD") == FREERTOS and
            not git(provider, "status", "--porcelain"), "exact clean FreeRTOS kernel checkout required")
    require(not git(ROOT, "status", "--porcelain", "--untracked-files=no"), "tracked ZARC checkout not clean")
    revision = git(ROOT, "rev-parse", "HEAD")
    output.mkdir()
    flags = ["-std=gnu17", "-O2", "-Iinclude", "-Iexamples/thermal"]
    control, native, direct = [output / name for name in ("control.o", "freertos_thermal", "direct_thermal")]
    call(["cc", "--version"], output, "compiler")
    call(["cc", *flags, "-Wall", "-Wextra", "-Werror", "-c", "src/control.c", "-o", control], output, "controller")
    control_sha = sha(control)
    call(["cc", *flags, "-Wall", "-Wextra", "-Werror", "examples/thermal/record.c", control, "-o", direct],
         output, "build-host")
    call(["cc", *flags, "-pthread", "-I" + APP,
          "-I" + str(provider / "include"), "-I" + str(provider / POSIX),
          APP + "/thermal.c", *[provider / p for p in SOURCES], control, "-o", native], output, "build-freertos")
    require(sha(control) == control_sha, "common controller object changed")
    native_stdout = call([native], output, "freertos", timeout=10)
    frames = parse_output(native_stdout)
    info = [line for line in native_stdout.splitlines() if line.startswith("HOSTED_FREERTOS_COMPLETE ")]
    match = re.fullmatch(r"HOSTED_FREERTOS_COMPLETE stack_words=4096 word_bytes=([0-9]+) task_control_bytes=([0-9]+)",
                         info[0] if len(info) == 1 else "")
    require(match is not None, "scheduler did not end successfully")
    for case in SCENARIOS:
        raw = call([direct, case], output, "host-" + case)
        observed = [loads(line) for line in raw.splitlines()]
        verify_oracle(observed, case)
        require(observed == frames[case], case + ": FreeRTOS differs from direct execution")
    license_file = provider / "LICENSE.md"
    if not license_file.is_file():
        license_file = provider / "LICENSE"
    (output / "upstream-license.txt").write_bytes(license_file.read_bytes())
    summary = {"schema": 1, "source_commit": revision, "freertos_kernel_commit": FREERTOS,
               "provider": "FreeRTOS upstream GCC POSIX hosted kernel",
               "compiled_input_sha256": {name: sha(provider / name) for name in SOURCES},
               "upstream_license_sha256": sha(license_file), "controller_object_sha256": control_sha,
               "executables_sha256": {"freertos": sha(native), "direct": sha(direct)},
               "result": "HOSTED_SCHEDULER_EXACT_ORACLE_AND_DIRECT_MATCH", "logical_frames": 20,
               "declared_task_stack_words": 4096, "stack_word_bytes": int(match[1]),
               "static_task_control_bytes": int(match[2]),
               "authority": "synthetic thermal observations only; no physical I/O",
               "stack_high_water_and_wall_timing": "NOT MEASURED",
               "physical_execution": "NOT RUN", "provider_admission": "OPEN", "independent_review": "OPEN"}
    write(output / "comparison.json", summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("provider", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.provider, args.output), sort_keys=True))


if __name__ == "__main__":
    main()
