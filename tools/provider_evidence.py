# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Reconcile trusted provider artifacts from one exact source checkout.

Does not execute binaries or authenticate artifact origin. Missing providers remain explicit.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
from lab_recording import SCENARIOS, PROVIDER, NATIVE_PROVIDER, load, loads, require
from reference_lab import verify_oracle

KINDS=("native","qemu","renode","silkit")
def read_json(path):
    with Path(path).open("rb") as f:raw=f.read(262145)
    require(0<len(raw)<=262144,"provider report size")
    return loads(raw.decode("utf-8")),hashlib.sha256(raw).hexdigest()

def hex_id(value,n):
    return type(value) is str and re.fullmatch(r"[a-f0-9]{"+str(n)+"}",value) is not None

def hosts(directory):
    records={s:load(Path(directory)/(s+"-host.json")) for s in SCENARIOS}
    rev=records["nominal"]["source_commit"]
    binary=records["nominal"]["binary_sha256"]
    for s,r in records.items():
        require(r["provider"]==PROVIDER and r["scenario"]==s and r["source_commit"]==rev
                and r["binary_sha256"]==binary,"mixed host identity")
        verify_oracle(r["frames"],s)
    return records

def same_frames(frames,reference):
    require(type(frames) is dict and set(frames)==set(SCENARIOS),"provider scenario inventory")
    for s,observations in frames.items():
        verify_oracle(observations,s)
        require(observations==reference[s]["frames"],"provider frame mismatch: "+s)

def collect(reference,provided):
    require(set(provided)<=set(KINDS),"unknown provider")
    rev=reference["nominal"]["source_commit"];host_digest=reference["nominal"]["binary_sha256"]
    result={}
    for kind in KINDS:
        if kind not in provided:
            result[kind]={"status":"MISSING"};continue
        directory=Path(provided[kind]);report,sha=read_json(directory/"comparison.json")
        require(type(report) is dict and report.get("source_commit")==rev and
                report.get("qualification_asserted") is False,"mixed revision or scope: "+kind)
        if kind=="native":
            require(report.get("provider")==NATIVE_PROVIDER and report.get("comparison")=="exact logical frame match","native identity")
            frames={}
            for s in SCENARIOS:
                record=load(directory/(s+".json"))
                require(record["provider"]==NATIVE_PROVIDER and record["scenario"]==s and record["source_commit"]==rev
                        and record["binary_sha256"]==report.get("native_binary_sha256") and
                        record["provider_details"]["zephyr_commit"]==report.get("zephyr_commit") and
                        record["provider_details"]["manifest_sha256"]==report.get("manifest_sha256"),"native record identity")
                frames[s]=record["frames"]
            identity={k:report[k] for k in ("native_binary_sha256","zephyr_commit","manifest_sha256")}
        elif kind=="qemu":
            require(report.get("provider")=="upstream-qemu-zephyr" and report.get("board") in
                    ("qemu_cortex_m3","qemu_cortex_m3/ti_lm3s6965") and report.get("comparison")=="exact logical frame match","QEMU scope")
            frames=report.get("scenarios")
            identity={k:report[k] for k in ("elf_sha256","zephyr_commit","manifest_sha256","raw_log_sha256","twister_report_sha256")}
        elif kind=="renode":
            require(report.get("provider")=="upstream-renode" and report.get("board")=="stm32f4_disco" and
                    re.search(r"(?<![A-Za-z0-9])v?1\.16\.0(?:\.[0-9]+)?(?=\s|$)",report.get("version_output","")) is not None,"Renode scope")
            frames=report.get("frames")
            identity={k:report[k] for k in ("elf_sha256","zephyr_commit","manifest_sha256","uart_sha256")}
        else:
            require(report.get("provider")=="upstream SIL Kit 5.0.7" and report.get("virtual_step_ms")==10
                    and report.get("delivery_delay_ms")==10 and report.get("repetitions")==2,"SIL Kit scope")
            # A different host build may have a different binary digest; do not silently relabel it.
            require(hex_id(report.get("host_binary_sha256"),64),"SIL Kit host identity")
            obs=report.get("observations")
            require(type(obs) is dict and set(obs)==set(SCENARIOS),"SIL Kit scenario inventory")
            frames={}
            for s,o in obs.items():
                require(o.get("silkit_virtual_ms")==[10,20,30,40,50],"SIL Kit virtual grid")
                frames[s]=o["frames"]
            identity={k:report[k] for k in ("registry_sha256","system_controller_sha256","participant_sha256","host_binary_sha256")}
        require(all(hex_id(v,40 if k=="zephyr_commit" else 64) for k,v in identity.items()),"provider artifact identity")
        same_frames(frames,reference)
        result[kind]={"status":"MATCHED_LOGICAL_FRAMES","report_sha256":sha,"identity":identity,
                      "limitations":report.get("limitations","See provider record for scope")}
    return {"schema":1,"source_commit":rev,"host_binary_sha256":host_digest,
            "scenarios":list(SCENARIOS),"providers":result,
            "all_present":all(v["status"]!="MISSING" for v in result.values()),
            "qualification_asserted":False,"independent_review":"OPEN",
            "limitations":"Trusted caller-supplied artifacts; source revision and logical frame comparison only. No artifact authentication, physical timing, or acceptance."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("host_directory",type=Path)
    for k in KINDS:p.add_argument("--"+k,type=Path)
    a=p.parse_args()
    print(json.dumps(collect(hosts(a.host_directory),{k:getattr(a,k) for k in KINDS if getattr(a,k)}),indent=2,sort_keys=True))
if __name__=="__main__":main()
