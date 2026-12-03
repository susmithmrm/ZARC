# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import contextlib
from pathlib import Path
import sqlite3
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from observation_interruption_recovery import BOUNDARIES, SEED, connection_probe, disposition, store


class RecoveryTests(unittest.TestCase):
    def test_scoped_recovered_data_does_not_infer_current_quality(self):
        for version in (1, 2):
            row = SEED if version == 1 else {**SEED, "quality": 0}
            data = {"status": "STORED_OBSERVATION", "schema": version, "record": row, "current_measurement": False}
            self.assertTrue(disposition(data, version).startswith("RECOVERED_"))
            with self.assertRaisesRegex(ValueError, "inconsistent"):
                disposition({**data, "current_measurement": True}, version)

    def test_probes_observe_real_existing_migration_statement_order(self):
        for prefix, version in BOUNDARIES.values():
            with self.subTest(prefix=prefix), contextlib.closing(sqlite3.connect(":memory:", isolation_level=None)) as db:
                db.executescript("CREATE TABLE observation (id INTEGER PRIMARY KEY, payload BLOB NOT NULL, sha256 TEXT NOT NULL); PRAGMA user_version=1;")
                store.replace_block(db, SEED, 1)
                events = []

                def reached(sql):
                    events.append((sql, db.in_transaction))
                    self.assertTrue(sql.startswith(prefix))

                with patch.object(store, "connect", return_value=db), patch.object(store, "closing", contextlib.nullcontext):
                    with connection_probe(prefix, reached):
                        store.migrate_v1_to_v2("local-memory-fixture")
                self.assertEqual(len(events), 1)
                self.assertEqual(events[0][1], version == 1)
                self.assertEqual(store.schema(db), 2)


if __name__ == "__main__":
    unittest.main()
