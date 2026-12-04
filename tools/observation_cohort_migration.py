# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Observe dependency-ordered migration of two disposable local SQLite data units."""
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
from tempfile import TemporaryDirectory

from lab_recording import require
import observation_store as store

SEEDS = {"gateway": {"generation": 4, "temperature_mc": 31000},
         "edge": {"generation": 6, "temperature_mc": 32000}}
WINDOWS = {(1, 1), (2, 1), (2, 2)}


def describe(path):
    if not path.is_file():
        return {"schema": None, "file_sha256": None, "status": "UNAVAILABLE", "record": None}
    observed = store.read(path)
    return {**observed, "file_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def snapshots(root):
    return {unit: describe(root / (unit + ".sqlite")) for unit in SEEDS}


def allowed(cohort, unit):
    gateway, edge = (cohort[k]["schema"] for k in ("gateway", "edge"))
    if (gateway, edge) not in WINDOWS or cohort[unit]["schema"] != 1:
        return False
    return (unit == "gateway" and gateway == edge == 1) or (unit == "edge" and gateway == 2)


def switch(root, unit, *, demand_measurement=False):
    before = snapshots(root)
    if not allowed(before, unit):
        return {"requested": unit, "status": "PAUSED_BY_SCOPE_OR_ORDER", "before": before, "after": snapshots(root)}
    original = root / (unit + ".sqlite")
    staged = root / (unit + "-staged.sqlite")
    shutil.copyfile(original, staged)
    store.migrate_v1_to_v2(staged)
    attempt = describe(staged)
    require(attempt["schema"] == 2 and attempt["current_measurement"] is False and
            attempt["record"] == {**SEEDS[unit], "quality": 0}, "unexpected migrated stored value")
    if demand_measurement:
        # The stricter local fixture refuses publication. The actual old bytes
        # stay selected; migrated but unavailable quality is not a measurement.
        staged.unlink()
        status = "HEALTH_REFUSED_PRIOR_INTACT"
    else:
        staged.replace(original)
        status = "FIXTURE_ACTIVATED"
    after = snapshots(root)
    require((after["gateway"]["schema"], after["edge"]["schema"]) in WINDOWS,
            "fixture compatibility window violation")
    peer = "gateway" if unit == "edge" else "edge"
    require(before[peer] == after[peer], "independent local peer unexpectedly changed")
    require(after[unit] == (before[unit] if demand_measurement else attempt), "wrong final observed identity")
    return {"requested": unit, "status": status, "before": before, "staged": attempt, "after": after}


def exercise(root):
    root.mkdir()
    for unit, seed in SEEDS.items():
        path = root / (unit + ".sqlite")
        store.create(path, 1)
        store.write(path, seed)
    out = [switch(root, "edge"), switch(root, "gateway")]
    edge = root / "edge.sqlite"
    held = root / "offline-edge.sqlite"
    edge.replace(held)
    offline = switch(root, "edge")
    require(offline["before"]["edge"]["status"] == "UNAVAILABLE" and
            offline["before"]["edge"]["file_sha256"] is None, "no inferred offline identity")
    held.replace(edge)
    out += [offline, switch(root, "edge", demand_measurement=True), switch(root, "edge")]
    require([row["status"] for row in out] == ["PAUSED_BY_SCOPE_OR_ORDER", "FIXTURE_ACTIVATED",
                                              "PAUSED_BY_SCOPE_OR_ORDER", "HEALTH_REFUSED_PRIOR_INTACT",
                                              "FIXTURE_ACTIVATED"], "unexpected rollout dispositions")
    return out


def main():
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    with TemporaryDirectory(prefix="zarc-two-store-cohort-") as work:
        result = exercise(Path(work) / "cohort")
    print(json.dumps({"schema": 1, "source_commit": revision, "sqlite_version": sqlite3.sqlite_version,
                      "scope": "DISPOSABLE_TWO_LOCAL_DATA_UNITS", "compatibility_windows": sorted(WINDOWS),
                      "steps": result, "external_coordinator": "NOT RUN", "physical_hil": "NOT RUN",
                      "interrupted_activation": "NOT RUN", "deployment_policy_approval": "OPEN"},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
