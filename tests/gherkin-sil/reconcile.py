# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Reconcile independently captured scenario records; neither runner imports this script."""
import hashlib
import json
import os
from pathlib import Path
import re
import sys

CASES = {"nominal", "stale", "invalid", "duplicate"}


def trace(path):
    raw = path.read_bytes()
    if not 0 < len(raw) <= 8192:
        raise ValueError("unexpected test record size")
    result = {}
    for line in raw.splitlines():
        obj = json.loads(line)
        if set(obj) != {"scenario", "sha256", "demand", "faults"} or obj["scenario"] in result:
            raise ValueError("duplicate or unknown test record fields")
        if not re.fullmatch(r"[a-f0-9]{64}", obj["sha256"]):
            raise ValueError("expected output digest")
        for field in ("demand", "faults"):
            if not isinstance(obj[field], list) or len(obj[field]) != 5 or any(type(x) is not int for x in obj[field]):
                raise ValueError("unexpected replay vector")
        result[obj["scenario"]] = obj
    if result.keys() != CASES:
        raise ValueError("incomplete test case inventory")
    return result


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(root, directory):
    behave = trace(directory / "behave.jsonl")
    cucumber = trace(directory / "cucumber-js.jsonl")
    if behave != cucumber:
        raise ValueError("independent test harnesses disagree")
    case = root / "tests/gherkin-sil"
    node = root / "tests/gherkin-sil-node"
    adapters = {"behave": case / "features/steps/recorder.py", "cucumber_js": node / "recorder.cjs"}
    metadata = {k: {"source_lines": len(path.read_text().splitlines()),
                    "adapter_sha256": sha(path)}
                for k, path in adapters.items()}
    for key, name, lock in [("behave", "behave", case / "requirements.txt"),
                            ("cucumber_js", "cucumber-js", node / "package-lock.json")]:
        metadata[key].update(version=(directory / (name + "-version.txt")).read_text().strip(),
                             dependency_lock_sha256=sha(lock))
    with (directory / "report.json").open("x", encoding="utf-8") as file:
        json.dump({"schema": 1, "source_commit": (directory / "checkout.txt").read_text().strip(),
                   "test_logic_sha256": sha(directory / "replay.feature"),
                   "recorder_sha256": sha(Path(os.environ["ZARC_SIL_RECORDER"])),
                   "scenario_count": len(behave), "scope": "HOST_SIL_ONLY", "MIL": "NOT RUN", "HIL": "NOT RUN",
                   "systems": metadata, "negative_control_refused_by_both": True,
                   "ASAM_XIL_conformance": "NOT CLAIMED", "independent_review": "OPEN"},
                  file, indent=2, sort_keys=True)


if __name__ == "__main__":
    main(*(Path(x) for x in sys.argv[1:]))
