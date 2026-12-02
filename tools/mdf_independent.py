# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Cross-library MDF 4.10 verification for trusted ZARC-generated recordings."""
import argparse
from importlib.metadata import version
import json
from pathlib import Path
from lab_recording import CHANNELS, digest, load, require, validate

READER = "4.5"

def compare(record, channels):
    import numpy as np
    validate(record)
    frames=record["frames"]
    origin=frames[0]["now_ms"]
    expected_time=np.array([f["now_ms"]-origin for f in frames],dtype=np.float64)/1000
    masters=set()
    for name,(unit,dtype) in CHANNELS.items():
        require(name in channels, "missing MDF channel: "+name)
        ch=channels[name]
        require(ch.get("unit","")==unit, "MDF unit mismatch: "+name)
        raw=ch["data"]
        require(not np.ma.is_masked(raw), "masked MDF sample: "+name)
        values=np.asarray(raw)
        expected=np.array([f[name] for f in frames],dtype=dtype)
        require(values.dtype.kind==expected.dtype.kind and values.dtype.itemsize==expected.dtype.itemsize,
                "MDF integer type mismatch: "+name)
        require(np.array_equal(values,expected), "MDF data mismatch: "+name)
        master=ch["master"]
        require(master in channels, "missing MDF time master: "+name)
        masters.add(master)
        time=channels[master]
        require(time.get("masterType")==1 and time.get("unit")=="s" and not np.ma.is_masked(time["data"]) and
                np.array_equal(np.asarray(time["data"]),expected_time), "MDF time mismatch: "+name)
    require(len(masters)==1 and set(channels)==set(CHANNELS)|masters, "unexpected MDF channels")
    return {"channels":sorted(CHANNELS),"samples_per_channel":len(frames),
            "logical_origin_ms":origin,"review":"OPEN","qualification_asserted":False}

def verify(record, path):
    require(version("mdfreader")==READER,"unsupported independent reader")
    from mdfreader import Mdf
    path=Path(path)
    require(0<path.stat().st_size<=4*1024*1024,"MDF size limit")
    before=digest(path)
    with path.open("rb") as stream:
        require(stream.read(16).startswith(b"MDF     4.10"),"expected MDF 4.10")
    data=Mdf(str(path))
    report=compare(record,data)
    require(digest(path)==before,"MDF changed during read")
    return {**report,"reader":"mdfreader","reader_version":READER,"mdf_sha256":before,
            "source_commit":record["source_commit"],"binary_sha256":record["binary_sha256"],
            "limitations":"Independent reader implementation; not independent human review or ASAM conformity."}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording",type=Path)
    parser.add_argument("mdf",type=Path)
    args=parser.parse_args()
    print(json.dumps(verify(load(args.recording),args.mdf),sort_keys=True,indent=2))

if __name__=="__main__":
    main()
