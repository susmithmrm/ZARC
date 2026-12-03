# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from observation_store import create,read,write,migrate_v1_to_v2
from scoped_evidence import canonical,sha
from reference_lab import run
BINARY=Path(sys.argv.pop(1))

class Store(unittest.TestCase):
    def test_interruption_and_corruption(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"store.db";create(path)
            self.assertEqual(read(path)["reason"],"EMPTY")
            actual=run(BINARY,"nominal")["frames"]
            def record(f):return {"generation":f["generation"],"temperature_mc":f["temperature_mc"],"quality":f["input_quality"]}
            first=record(actual[0]);last=record(actual[-1])
            write(path,first)
            self.assertEqual(read(path)["record"],first)
            self.assertFalse(read(path)["current_measurement"])
            # Terminate a separate process during an actual uncommitted SQLite update.
            script="import os,sqlite3,sys; c=sqlite3.connect(sys.argv[1]); c.execute('PRAGMA synchronous=FULL'); c.execute('BEGIN IMMEDIATE'); c.execute('UPDATE observation SET payload=?, sha256=? WHERE id=1',(bytes.fromhex(sys.argv[2]),sys.argv[3])); os._exit(23)"
            raw=canonical(last)
            child=subprocess.run([sys.executable,"-c",script,str(path),raw.hex(),sha(raw)],timeout=5)
            self.assertEqual(child.returncode,23)
            self.assertEqual(read(path)["record"],first)
            write(path,last);self.assertEqual(read(path)["record"],last)
            for bad in (last,dict(last,generation=2**53),dict(last,quality=True),dict(last,temperature_mc=126000)):
                with self.assertRaises(ValueError):write(path,bad)
            self.assertEqual(read(path)["record"],last)
            with sqlite3.connect(path) as db:db.execute("UPDATE observation SET sha256='wrong' WHERE id=1")
            self.assertEqual(read(path)["status"],"UNAVAILABLE")
            with self.assertRaises(ValueError):write(path,dict(last,generation=10))
            with self.assertRaises(FileExistsError):create(path)
    def test_migration(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"v1.db";create(p,1)
            old={"generation":2,"temperature_mc":30000};write(p,old)
            migrate_v1_to_v2(p)
            self.assertEqual(read(p)["record"],dict(old,quality=0))
            with self.assertRaises(ValueError):migrate_v1_to_v2(p)
            with sqlite3.connect(p) as db:db.execute("PRAGMA user_version=9")
            self.assertEqual(read(p)["status"],"UNAVAILABLE")
            self.assertEqual(read(Path(d)/"missing.db")["status"],"UNAVAILABLE")
            self.assertFalse((Path(d)/"missing.db").exists())
            oversized=Path(d)/"oversized.db";oversized.write_bytes(b"x"*(1024*1024+1))
            self.assertEqual(read(oversized)["status"],"UNAVAILABLE")
if __name__=="__main__":unittest.main()
