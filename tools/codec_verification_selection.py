# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Plan and run bounded codec verification, recording failures and omissions."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
RULE = "codec-host-selection-v1"
SHARED = {"src/control.c", "include/zarc/control.h", "CMakeLists.txt", "tests/control_test.c"}
COMMON = ("src/observation_codec.c", "src/control.c")
SUITES = {
    "observation_codec_contract": "tests/observation_codec_test.c",
    "control_contract": "tests/control_test.c",
}
EXTERNAL = {
    "zephyr_replay": "Native simulator and provider comparison are outside this host fixture.",
    "external_packed_peer": "No selected independent conventional frame peer is allocated.",
    "physical_verification": "No approved bench or physical acceptance conditions are allocated.",
}


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def proof(result):
    return {"returncode": result.returncode, "stdout_tail": result.stdout[-2048:],
            "stderr_tail": result.stderr[-2048:]}


def selection(paths):
    changed = set(paths)
    shared = sorted(changed & SHARED)
    actual = ["observation_codec_contract"]
    entries = {"observation_codec_contract": {"state": "SELECTED", "reason": "Baseline codec contract."}}
    if shared:
        actual.append("control_contract")
        entries["control_contract"] = {"state": "SELECTED", "reason": "Shared input changed.", "inputs": shared}
    else:
        entries["control_contract"] = {"state": "OMITTED", "reason": "No direct control or common build input changed."}
    entries.update({name: {"state": "OMITTED", "reason": reason} for name, reason in EXTERNAL.items()})
    return {"selected": actual, "decisions": entries}


def shell(args, cwd=ROOT, timeout=30):
    return subprocess.run(args, cwd=cwd, text=True, encoding="utf-8", errors="replace", capture_output=True, timeout=timeout)


def git(*args):
    result = shell(["git", *args])
    result.check_returncode()
    return result.stdout


def revision(value):
    if re.fullmatch(r"[a-f0-9]{40}", value) is None:
        raise ValueError("use a full commit SHA")
    if git("rev-parse", "--verify", value + "^{commit}").strip() != value:
        raise ValueError("unknown or noncommit revision")
    return value


def case_result(build, run, binary_sha256=None):
    if build.returncode != 0:
        if run is not None:
            raise ValueError("case cannot execute after failed build")
        return {"state": "BUILD_FAILED", "build": proof(build), "execution": None}
    if run is None:
        return {"state": "NOT_EXECUTED", "build": proof(build), "execution": None}
    return {"state": "PASS" if run.returncode == 0 else "FAIL", "build": proof(build),
            "execution": proof(run), "binary_sha256": binary_sha256}


def checkout_plan(base):
    head = revision(git("rev-parse", "HEAD").strip())
    base = revision(base)
    if git("status", "--porcelain", "--untracked-files=no"):
        raise ValueError("tracked checkout changes must be committed before recording evidence")
    if git("merge-base", base, head).strip() != base:
        raise ValueError("base is not an ancestor of tested checkout")
    changed = [path for path in git("diff", "--name-only", "-z", "--no-renames", base, head, "--").split("\0") if path]
    return {"base": base, "checkout": head, "changed_paths": sorted(changed),
            "policy": RULE, "scope": "direct-host-compiler-codec-sample", **selection(changed)}


def run_case(compiler, test_path, binary):
    build = shell([compiler, "-std=c17", "-Wall", "-Wextra", "-Wpedantic", "-Werror", "-Iinclude",
                   *COMMON, test_path, "-o", str(binary)])
    if build.returncode:
        return case_result(build, None)
    if not binary.is_file():
        return case_result(build, None)
    return case_result(build, shell([str(binary)]), digest(binary.read_bytes()))


def execute(plan, compiler):
    cases = {}
    with tempfile.TemporaryDirectory() as work:
        for name in plan["selected"]:
            try:
                cases[name] = run_case(compiler, SUITES[name], Path(work) / name)
            except (OSError, subprocess.TimeoutExpired) as exc:
                cases[name] = {"state": "ERROR", "reason": str(exc)[-2048:]}
    healthy = all(v["state"] == "PASS" for v in cases.values())
    return {"policy": RULE, "checkout": plan["checkout"], "plan_sha256": digest(canonical(plan)),
            "compiler_command": compiler, "cases": cases,
            "omitted": {name: decision["reason"] for name, decision in plan["decisions"].items()
                        if decision["state"] == "OMITTED"},
            "result": "SELECTED_CASES_PASSED" if healthy else "SELECTED_CASES_INCOMPLETE_OR_FAILED",
            "approval": "OPEN"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    plan = checkout_plan(args.base)
    args.output.mkdir()
    (args.output / "plan.json").write_bytes(canonical(plan))
    report = execute(plan, os.environ.get("CC", "cc"))
    (args.output / "results.json").write_bytes(canonical(report))
    return 0 if report["result"] == "SELECTED_CASES_PASSED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
