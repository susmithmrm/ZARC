# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Scoped VSS 4.2 mapping; no vehicle binding or authority."""
from decimal import Decimal
import argparse
import hashlib
import json
from pathlib import Path
import re
from lab_recording import loads, require

VERSION="4.2"
BENCH="BENCH.SyntheticVehicleSpeed"
SIGNAL="Vehicle.Speed"
FACTOR=Decimal("0.0036")
MAX_SPEED_MM_S=100000  # candidate synthetic bench envelope, not VSS limit
def catalog_digest(raw):
    require(type(raw) is bytes and 0<len(raw)<=16*1024*1024,"catalog size")
    return hashlib.sha256(raw).hexdigest()

def validate_catalog(raw, expected_sha):
    require(re.fullmatch(r"[a-f0-9]{64}",expected_sha) is not None
            and catalog_digest(raw)==expected_sha,"catalog identity mismatch")
    catalog=loads(raw.decode("utf-8"))
    try:
        signal=catalog["Vehicle"]["children"]["Speed"]
    except (KeyError,TypeError):
        raise ValueError("unsupported catalog: missing Vehicle.Speed")
    require(signal.get("type")=="sensor" and signal.get("datatype")=="float"
            and signal.get("unit")=="km/h","incompatible VSS signal definition")
    return expected_sha

def base(sample):
    require(type(sample) is dict and set(sample)=={"id","unit","value","quality","logical_ms","authority","schema_version"},"sample fields")
    require(sample["quality"] in ("VALID","INVALID","UNAVAILABLE") and
            type(sample["logical_ms"]) is int and 0<=sample["logical_ms"]<=86400000
            and sample["authority"]=="synthetic-observation-only","quality/time/authority")
    require((sample["value"] is None)==(sample["quality"]!="VALID"),"invalid quality value")

def forward(sample,raw_catalog,expected_sha):
    validate_catalog(raw_catalog,expected_sha)
    base(sample)
    require(sample["id"]==BENCH and sample["unit"]=="mm/s" and sample["schema_version"]=="1","unmapped BENCH signal")
    value=sample["value"]
    require(value is None or type(value) is int and 0<=value<=MAX_SPEED_MM_S,"bench range")
    return {**sample,"id":SIGNAL,"unit":"km/h","schema_version":VERSION,
            "value":None if value is None else format(Decimal(value)*FACTOR,"f")}

def reverse(sample,raw_catalog,expected_sha):
    validate_catalog(raw_catalog,expected_sha)
    base(sample)
    require(sample["id"]==SIGNAL and sample["unit"]=="km/h" and sample["schema_version"]==VERSION,
            "unsupported VSS signal/version")
    value=sample["value"]
    if value is not None:
        require(type(value) is str and re.fullmatch(r"(0|[1-9][0-9]{0,2})(\.[0-9]{1,4})?",value)
                is not None,"exact decimal value required")
        x=Decimal(value)/FACTOR
        require(x==x.to_integral_value() and 0<=x<=MAX_SPEED_MM_S,"lossy or out-of-range conversion")
        value=int(x)
    return {**sample,"id":BENCH,"unit":"mm/s","schema_version":"1","value":value}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("direction",choices=["forward","reverse"])
    p.add_argument("catalog",type=Path)
    p.add_argument("catalog_sha256")
    p.add_argument("sample",type=Path)
    a=p.parse_args()
    with a.catalog.open("rb") as f: raw=f.read(16*1024*1024+1)
    with a.sample.open("rb") as f: payload=f.read(4097)
    require(0<len(payload)<=4096,"sample size")
    sample=loads(payload.decode("utf-8"))
    result=(forward if a.direction=="forward" else reverse)(sample,raw,a.catalog_sha256)
    print(json.dumps({"sample":result,"vss_release":VERSION,"catalog_sha256":a.catalog_sha256,
                      "qualification_asserted":False,"binding":"synthetic-bench-only"},sort_keys=True))

if __name__=="__main__":
    main()
