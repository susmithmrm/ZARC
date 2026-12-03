# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Interrupt the real SQLite migration of a disposable benign host fixture."""
from contextlib import contextmanager
import hashlib
import json
import multiprocessing
from pathlib import Path
import signal
import sqlite3
import subprocess
from tempfile import TemporaryDirectory
import time

from lab_recording import require
import observation_store as store

SEED = {"generation": 17, "temperature_mc": 31000}
BOUNDARIES = {
    "transaction_begun_no_write": ("BEGIN IMMEDIATE", 1),
    "new_payload_written_before_schema": ("INSERT INTO observation(", 1),
    "new_schema_written_before_commit": ("PRAGMA user_version=2", 1),
    "commit_returned_before_connection_close": ("COMMIT", 2),
}


class ObservedConnection:
    """Proxy only after SQLite returns from a selected statement; no extra SQLite writes."""
    def __init__(self, base, expected_prefix, signal_parent):
        self.base = base
        self.expected_prefix = expected_prefix
        self.signal_parent = signal_parent

    def execute(self, sql, *args):
        result = self.base.execute(sql, *args)
        if sql.startswith(self.expected_prefix):
            self.signal_parent(sql)
        return result

    def __getattr__(self, key):
        return getattr(self.base, key)


@contextmanager
def connection_probe(prefix, waiting):
    standard = store.connect

    def connect(path):
        return ObservedConnection(standard(path), prefix, waiting)

    store.connect = connect
    try:
        yield
    finally:
        store.connect = standard


def child(path, boundary, sender):
    prefix, _ = BOUNDARIES[boundary]

    def reached(sql):
        sender.send({"boundary": boundary, "executed_prefix": prefix, "matched_statement": sql.startswith(prefix)})
        time.sleep(20)
        raise TimeoutError("parent did not interrupt fixture")

    with connection_probe(prefix, reached):
        store.migrate_v1_to_v2(path)
    raise RuntimeError("expected boundary not reached")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def disposition(observed, expected_schema):
    record = SEED if expected_schema == 1 else {**SEED, "quality": 0}
    require(observed.get("status") == "STORED_OBSERVATION" and
            observed.get("schema") == expected_schema and observed.get("record") == record and
            observed.get("current_measurement") is False,
            "restart has inconsistent schema or scoped observation")
    return "RECOVERED_PRIOR_SCHEMA" if expected_schema == 1 else "RECOVERED_COMMITTED_SCHEMA"


def exercise(root, boundary):
    path = root / (boundary + ".sqlite")
    store.create(path, 1)
    store.write(path, SEED)
    initial = store.read(path)
    disposition(initial, 1)
    original = sha(path)
    ctx = multiprocessing.get_context("spawn")
    reader, writer = ctx.Pipe(duplex=False)
    process = ctx.Process(target=child, args=(path, boundary, writer))
    process.start()
    writer.close()
    try:
        require(reader.poll(8), "child never reached exact interruption boundary")
        marker = reader.recv()
        require(marker == {"boundary": boundary, "executed_prefix": BOUNDARIES[boundary][0],
                           "matched_statement": True}, "invalid boundary marker")
        process.kill()
        process.join(8)
        require(process.exitcode == -signal.SIGKILL, "child did not terminate by requested signal")
        journal_seen = path.with_name(path.name + "-journal").exists()
        reopened = store.read(path)
        outcome = disposition(reopened, BOUNDARIES[boundary][1])
        return {"boundary": boundary, "observed_marker": marker, "termination_signal": "SIGKILL",
                "rollback_journal_present_before_reopen": journal_seen,
                "original_file_sha256": original, "reopened_file_sha256": sha(path),
                "disposition": outcome, "reopened_state": reopened}
    finally:
        reader.close()
        if process.is_alive():
            process.kill()
            process.join(8)
        if not process.is_alive():
            process.close()


def main():
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    with TemporaryDirectory(prefix="zarc-db-interruption-") as work:
        records = [exercise(Path(work), boundary) for boundary in BOUNDARIES]
    print(json.dumps({"schema": 1, "source_commit": revision, "sqlite_version": sqlite3.sqlite_version,
                      "scope": "DISPOSABLE_HOST_SQLITE_DATA_ONLY", "scenarios": records,
                      "power_cut": "NOT RUN", "flash_boot": "NOT RUN",
                      "approved_deployment": "OPEN", "independent_review": "OPEN"},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
