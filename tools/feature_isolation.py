# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Compare actual feature-on/off Linux ELF outputs and core oracle."""
import argparse
import json
from pathlib import Path
import subprocess
from lab_recording import digest,require
MARKER=b"ZARC_OPTIONAL_OBSERVATION_FIXTURE_V1"
SYMBOLS=("zarc_fixture_observation_data","zarc_fixture_observation_tag")
def inspect(binary,enabled):
    binary=Path(binary)
    require(binary.is_file() and 0<binary.stat().st_size<=8*1024*1024,"ELF size")
    raw=binary.read_bytes()
    require(raw[:4]==b"\x7fELF","Linux ELF required")
    nm=subprocess.check_output(["nm","--defined-only",str(binary)],text=True,timeout=10)
    names={line.split()[-1] for line in nm.splitlines() if line.split()}
    mapping=binary.with_name("feature_fixture.map")
    require(mapping.is_file() and 0<mapping.stat().st_size<=8*1024*1024,"link map")
    text=mapping.read_text(encoding="utf-8")
    require(all((s in names)==enabled and (s in text)==enabled for s in SYMBOLS),"feature symbol/map mismatch")
    require((MARKER in raw)==enabled,"feature-exclusive data mismatch")
    require("zarc_thermal_step" in names,"core symbol missing")
    output=subprocess.check_output([str(binary.resolve())],timeout=5).splitlines()
    require(output==([b"CORE_ORACLE_OK",MARKER] if enabled else [b"CORE_ORACLE_OK"]),"fixture oracle")
    return {"enabled":enabled,"binary_sha256":digest(binary),"map_sha256":digest(mapping),
            "bytes":len(raw),"optional_symbols_present":enabled,"optional_data_present":enabled,
            "core_oracle":"exact"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("disabled",type=Path);p.add_argument("enabled",type=Path)
    a=p.parse_args()
    print(json.dumps({"schema":1,"feature":"synthetic-observation-label","mandatory_core":"src/control.c",
                      "dependency_graph":{"synthetic-observation-label":["mandatory-core"],"mandatory-core":[]},
                      "off":inspect(a.disabled,False),"on":inspect(a.enabled,True),
                      "qualification_asserted":False,"limits":"Linux host ELF fixture only; no AI model, embedded image or full feature inventory claim."},indent=2))
if __name__=="__main__":main()
