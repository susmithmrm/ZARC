# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Single-block local observation persistence candidate using upstream SQLite.

Only trusted local fixture databases; no controller state reuse or embedded storage claim.
"""
import json
from pathlib import Path
import sqlite3
from contextlib import contextmanager,closing
from lab_recording import loads,require
from scoped_evidence import canonical,sha

MAX_DB_BYTES=1024*1024
MAX_PAYLOAD=256

def validate(record,version):
    require(type(version) is int and version in (1,2),"schema version")
    fields={"generation","temperature_mc"}|({"quality"} if version==2 else set())
    require(type(record) is dict and set(record)==fields,"observation schema")
    require(type(record["generation"]) is int and 0<=record["generation"]<=2**53-1,"generation")
    require(type(record["temperature_mc"]) is int and -40000<=record["temperature_mc"]<=125000,"temperature")
    if version==2:require(type(record["quality"]) is int and record["quality"] in (0,1),"quality")
    raw=canonical(record);require(len(raw)<=MAX_PAYLOAD,"block capacity")
    return raw

def connect(path):
    path=Path(path).resolve()
    require(path.is_file() and 0<path.stat().st_size<=MAX_DB_BYTES,"database missing or capacity")
    db=sqlite3.connect(path.as_uri()+"?mode=rw",uri=True,timeout=1.0,isolation_level=None)
    try:
        db.execute("PRAGMA trusted_schema=OFF")
        require(db.execute("PRAGMA journal_mode").fetchone()[0]=="delete","journal profile")
        db.execute("PRAGMA synchronous=FULL")
        db.execute("PRAGMA max_page_count=256")
        return db
    except BaseException:
        db.close();raise

@contextmanager
def transaction(db):
    db.execute("BEGIN IMMEDIATE")
    try:
        yield
        db.execute("COMMIT")
    except BaseException:
        if db.in_transaction:db.execute("ROLLBACK")
        raise

def create(path,version=2):
    require(type(version) is int and version in (1,2),"creation version")
    path=Path(path)
    # Exclusive filesystem creation prevents replacing a preexisting fixture.
    with path.open("xb"):pass
    with closing(sqlite3.connect(path,timeout=1.0,isolation_level=None)) as db:
        db.execute("PRAGMA page_size=4096")
        db.execute("PRAGMA journal_mode=DELETE")
        db.execute("PRAGMA synchronous=FULL")
        db.execute("PRAGMA max_page_count=256")
        with transaction(db):
            db.execute("CREATE TABLE observation (id INTEGER PRIMARY KEY CHECK(id=1), payload BLOB NOT NULL, sha256 TEXT NOT NULL)")
            db.execute("PRAGMA user_version="+str(version))

def schema(db):
    version=db.execute("PRAGMA user_version").fetchone()[0]
    require(version in (1,2),"unsupported schema")
    return version

def read_block(db,version):
    rows=db.execute("SELECT id,payload,sha256 FROM observation LIMIT 2").fetchall()
    if not rows:return None
    require(len(rows)==1 and rows[0][0]==1,"block inventory")
    _,raw,expected=rows[0]
    require(type(raw) is bytes and 0<len(raw)<=MAX_PAYLOAD and type(expected) is str and sha(raw)==expected,"block integrity")
    record=loads(raw.decode("utf-8"))
    require(validate(record,version)==raw,"canonical block")
    return record

def replace_block(db,record,version):
    raw=validate(record,version)
    db.execute("INSERT INTO observation(id,payload,sha256) VALUES (1,?,?) ON CONFLICT(id) DO UPDATE SET payload=excluded.payload,sha256=excluded.sha256",(raw,sha(raw)))

def write(path,record):
    # No automatic recovery or overwrite of corrupt existing data.
    with closing(connect(path)) as db,transaction(db):
        version=schema(db)
        validate(record,version)
        prior=read_block(db,version)
        require(prior is None or record["generation"]>prior["generation"],"generation must increase")
        replace_block(db,record,version)
    return {"disposition":"COMMITTED_LOCAL_FIXTURE","schema":version,"record_sha256":sha(validate(record,version)),
            "qualification_asserted":False}

def read(path):
    try:
        with closing(connect(path)) as db:
            db.execute("BEGIN")
            version=schema(db);record=read_block(db,version)
            db.execute("COMMIT")
        if record is None:return {"status":"UNAVAILABLE","reason":"EMPTY","schema":version,"record":None,"qualification_asserted":False}
        return {"status":"STORED_OBSERVATION","schema":version,"record":record,
                "current_measurement":False,"qualification_asserted":False}
    except (OSError,ValueError,UnicodeError,sqlite3.Error):
        return {"status":"UNAVAILABLE","reason":"MISSING_UNSUPPORTED_OR_INVALID","schema":None,"record":None,"qualification_asserted":False}

def migrate_v1_to_v2(path):
    with closing(connect(path)) as db,transaction(db):
        require(schema(db)==1,"only v1 to v2 migration")
        prior=read_block(db,1)
        if prior is not None:replace_block(db,{**prior,"quality":0},2)
        db.execute("PRAGMA user_version=2")
    return {"disposition":"MIGRATED_LOCAL_FIXTURE","from_schema":1,"to_schema":2,"retained_quality":"UNAVAILABLE",
            "qualification_asserted":False}
