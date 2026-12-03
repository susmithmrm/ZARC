# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Observe actual SQLite state across a disposable data-only activation fixture."""
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
from contextlib import closing
from tempfile import TemporaryDirectory

from lab_recording import require
import observation_store as store

START = {"generation": 7, "temperature_mc": 30000}
SLOTS = {1: "observation-v1.sqlite", 2: "observation-v2.sqlite"}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def select(root, slot):
    require(slot in SLOTS.values(), "unknown fixture slot")
    tmp = root / "pending-selector.txt"
    with tmp.open("x", encoding="ascii") as f:
        f.write(slot + "\n")
    tmp.replace(root / "active-selector.txt")


def observe(root):
    name = (root / "active-selector.txt").read_text(encoding="ascii").strip()
    require(name in SLOTS.values(), "unrecognized fixture selector")
    path = root / name
    return {"selected_slot": name, "selected_file_sha256": digest(path), "store_read": store.read(path)}


def healthy(snapshot, *, measured_quality_required):
    value = snapshot["store_read"]
    if value.get("status") != "STORED_OBSERVATION" or value.get("schema") != 2:
        return False
    record = value.get("record")
    return (record == {**START, "quality": 0} and not measured_quality_required and
            value.get("current_measurement") is False)


def initialize(root):
    previous = root / SLOTS[1]
    store.create(previous, 1)
    store.write(previous, START)
    select(root, SLOTS[1])
    return previous, observe(root)


def transition(root, *, measured_quality_required):
    previous, before = initialize(root)
    # A separate store remains readable; that is only local scope isolation.
    other_db = root / "unrelated-fixture.sqlite"
    store.create(other_db, 1)
    store.write(other_db, {"generation": 1, "temperature_mc": 20000})
    other_before = store.read(other_db), digest(other_db)
    next_db = root / SLOTS[2]
    shutil.copyfile(previous, next_db)
    migrated = store.migrate_v1_to_v2(next_db)
    select(root, SLOTS[2])
    attempted = observe(root)
    require(before["selected_file_sha256"] != attempted["selected_file_sha256"], "schema image did not change")
    require((store.read(other_db), digest(other_db)) == other_before,
            "independent local storage fixture changed during selection")
    decision = "HEALTH_CONFIRMED"
    if not healthy(attempted, measured_quality_required=measured_quality_required):
        select(root, SLOTS[1])
        decision = "HEALTH_REFUSED_RESTORED_EXACT_PRIOR"
    final = observe(root)
    require((store.read(other_db), digest(other_db)) == other_before,
            "independent local storage fixture changed")
    require(digest(previous) == before["selected_file_sha256"], "prior store altered")
    require(final == (before if measured_quality_required else attempted), "unexpected final active identity")
    return {"disposition": decision, "before": before, "attempted": attempted, "final": final,
            "actual_migration_result": migrated,
            "additional_measured_quality_required": measured_quality_required,
            "independent_local_store_unchanged": True}


def unsupported(root):
    previous, before = initialize(root)
    bad = root / "unsupported.sqlite"
    shutil.copyfile(previous, bad)
    with closing(sqlite3.connect(bad)) as db:
        db.execute("PRAGMA user_version=9")
    original_candidate_digest = digest(bad)
    try:
        store.migrate_v1_to_v2(bad)
    except ValueError as err:
        require(str(err) == "unsupported schema", "wrong refusal reason")
    else:
        raise ValueError("unsupported schema unexpectedly accepted")
    final = observe(root)
    require(before == final and digest(bad) == original_candidate_digest, "refusal mutated an image")
    return {"disposition": "UNSUPPORTED_MIGRATION_REFUSED", "before": before, "final": final,
            "unsupported_candidate_sha256": original_candidate_digest}


def main():
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    with TemporaryDirectory(prefix="zarc-state-activation-") as tmp:
        root = Path(tmp)
        scenarios = [root / name for name in ("healthy", "failed-health", "unsupported")]
        for case in scenarios:
            case.mkdir()
        results = [transition(scenarios[0], measured_quality_required=False),
                   transition(scenarios[1], measured_quality_required=True), unsupported(scenarios[2])]
    print(json.dumps({"schema": 1, "source_commit": revision, "sqlite_version": sqlite3.sqlite_version,
                      "scope": "DISPOSABLE_HOST_DATA_ONLY", "results": results, "physical_execution": "NOT RUN",
                      "interruption_or_power_loss": "NOT RUN", "approval": "OPEN"}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
