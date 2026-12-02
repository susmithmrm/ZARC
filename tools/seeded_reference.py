# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Seeded benign C fixture; exact fixed-oracle outputs and explicit stimulus identity."""
import argparse
import json
from pathlib import Path
import subprocess
from lab_recording import SCENARIOS,digest,loads,require,validate_frames
from reference_lab import EXPECTED,ROOT

def expected_inputs(seed,scenario):
    require(type(seed) is int and 0<=seed<=2**32-1 and scenario in SCENARIOS,"seed or scenario")
    x=seed; frames=[]
    for i,base in enumerate((20000,35000,45000,35000,25000)):
        x=(1664525*x+1013904223)%2**32
        t=i*10
        frames.append({"generation":i,"now_ms":t,"sequence":2 if scenario=="duplicate" and i==3 else i,
                       "measured_ms":9 if scenario=="stale" and i==3 else t,
                       "temperature_mc":base+x%2001-1000-(1000 if i==4 else 0),
                       "input_quality":0 if scenario=="invalid" and i==3 else 1})
    return frames

def run(binary,seed,scenario):
    stimuli=expected_inputs(seed,scenario)
    binary=Path(binary).resolve();before=digest(binary)
    rev=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    require(not subprocess.check_output(["git","status","--porcelain","--untracked-files=no"],cwd=ROOT,text=True).strip(),"tracked changes")
    result=subprocess.run([str(binary),str(seed),scenario],capture_output=True,text=True,check=True,timeout=5)
    require(len(result.stdout)<=16384 and digest(binary)==before,"output or binary identity")
    frames=validate_frames([loads(l) for l in result.stdout.splitlines()])
    demand,fault=EXPECTED[scenario]
    require(len(frames)==len(stimuli),"frame count")
    for i,(f,stimulus) in enumerate(zip(frames,stimuli)):
        require(all(f[k]==v for k,v in stimulus.items()) and
                f["simulated_demand_permille"]==demand[i] and f["fault"]==fault[i],"seeded oracle mismatch")
    return {"schema":1,"seed":seed,"generator":"lcg32-v1","scenario":scenario,"source_commit":rev,
            "binary_sha256":before,"frames":frames,"qualification_asserted":False,
            "limitations":"Host-only bounded synthetic variation within fixed threshold classes; not physical timing or random coverage."}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("binary",type=Path)
    p.add_argument("seed",type=int);p.add_argument("scenario",choices=SCENARIOS)
    a=p.parse_args();print(json.dumps(run(a.binary,a.seed,a.scenario),indent=2))
if __name__=="__main__":main()
