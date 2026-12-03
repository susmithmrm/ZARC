# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Run a controlled host-only thermal configuration change assurance drill."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
CONFIGURATIONS = {
    "before": {"off_mc": 25000, "on_mc": 40000, "maximum_age_ms": 20},
    "after": {"off_mc": 25000, "on_mc": 42000, "maximum_age_ms": 20},
}
EXPECTED = {"before": [0, 1000, 1000, 0], "after": [0, 0, 1000, 0]}
FOLLOW_UP = {
    "hardware": "Correlate the change with the selected sensor, controller and output interfaces on the approved bench.",
    "timing": "Recheck allocated sampling, detection and reaction budget on the selected configuration.",
    "independence": "Re-evaluate approval independence and related interference assumptions against the exact changed allocation.",
    "program": "Allocate and review applicable safety work products, assumptions and accountable ownership.",
}


def hash_data(data):
    return hashlib.sha256(data).hexdigest()


def summarize(observed):
    if observed != EXPECTED:
        raise ValueError("actual controller results differ from the preregistered host oracle")
    return {
        "configurations": CONFIGURATIONS,
        "changed_fields": ["on_mc"],
        "observed_demand": observed,
        "differing_generations": [i for i, v in enumerate(observed["before"]) if v != observed["after"][i]],
        "impact_assumptions": {
            "software": {"state": "HOST_OBSERVED", "scope": "Logical demand changed; no product check closed."},
            **{name: {"state": "OPEN", "required_follow_up": text} for name, text in FOLLOW_UP.items()},
        },
        "release_disposition": "BLOCKED_PENDING_REQUIRED_REVERIFICATION",
        "scope": "synthetic-host-change-drill",
        "formal_acceptance": "OPEN",
    }


def invoke(args):
    return subprocess.run(args, cwd=ROOT, timeout=30, check=True, stdout=subprocess.PIPE,
                          text=True).stdout


def execute():
    if invoke(["git", "status", "--porcelain", "--untracked-files=no"]):
        raise ValueError("evidence requires a clean tracked checkout")
    cc = os.environ.get("CC", "cc")
    with tempfile.TemporaryDirectory() as work:
        binary = Path(work) / "change-fixture"
        paths = ["src/control.c", "tests/thermal_change_audit_fixture.c"]
        invoke([cc, "-std=c17", "-Wall", "-Wextra", "-Wpedantic", "-Werror", "-Iinclude",
                *paths, "-o", str(binary)])
        raw = {name: invoke([str(binary), str(params["on_mc"])]) for name, params in CONFIGURATIONS.items()}
        observed = {name: [int(value) for value in text.splitlines()] for name, text in raw.items()}
        return {
            **summarize(observed),
            "checkout": invoke(["git", "rev-parse", "HEAD"]).strip(),
            "compiler": invoke([cc, "--version"]).splitlines()[0],
            "inputs": {name: hash_data((ROOT / name).read_bytes())
                       for name in paths + ["include/zarc/control.h", "tools/thermal_change_audit.py"]},
            "executable_sha256": hash_data(binary.read_bytes()),
            "raw_stdout": raw,
        }


if __name__ == "__main__":
    print(json.dumps(execute(), indent=2, sort_keys=True))
