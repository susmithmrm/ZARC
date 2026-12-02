# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Compare real seeded native_sim and host C executions against the independent oracle."""
import argparse
import json
from pathlib import Path
import re
import subprocess
from lab_recording import SCENARIOS,digest,loads,require,validate_frames
from seeded_reference import run
from reference_lab import EXPECTED

SEEDS=(0,1,2**32-1)
def parse_output(output):
    require(type(output) is str and len(output.encode("utf-8"))<=65536,"native output bound")
    records={(seed,s):[] for seed in SEEDS for s in SCENARIOS}
    complete=False
    for line in output.splitlines():
        if line=="ZARC_SEEDED_COMPLETE":
            require(not complete,"duplicate completion");complete=True
        elif line.startswith("ZARC_SEEDED "):
            require(not complete,"frame after completion")
            _,seed,scenario,payload=line.split(" ",3)
            require(seed in tuple(str(x) for x in SEEDS) and scenario in SCENARIOS,"seed or scenario")
            frames=records[(int(seed),scenario)]
            require(len(frames)<5,"extra frame")
            frames.append(loads(payload))
    require(complete,"missing completion")
    for frames in records.values():
        validate_frames(frames)
        require(len(frames)==5,"incomplete seeded recording")
    return records

def execute(native,host,commit,manifest,output):
    native,host,manifest,output=map(Path,(native,host,manifest,output))
    require(not output.exists() and re.fullmatch(r"[a-f0-9]{40}",commit) is not None,"output or Zephyr identity")
    native_sha,host_sha,manifest_sha=map(digest,(native,host,manifest))
    output.mkdir()
    observations={}
    for repeat in range(2):
        result=subprocess.run([str(native.resolve())],capture_output=True,text=True,timeout=30,check=True)
        require(digest(native)==native_sha and digest(host)==host_sha and digest(manifest)==manifest_sha,"input identity changed")
        (output/f"native-{repeat}.txt").write_text(result.stdout,encoding="utf-8")
        rows=parse_output(result.stdout)
        if repeat==0:
            for (seed,s),frames in rows.items():
                expected=run(host,seed,s)
                require(expected["frames"]==frames,"host/native seeded mismatch")
                observations[f"{seed}-{s}"]=expected
        else:
            require(all(observations[f"{seed}-{s}"]["frames"]==f for (seed,s),f in rows.items()),"native seeded repeat mismatch")
    (output/"manifest.yml").write_bytes(manifest.read_bytes())
    summary={"schema":1,"provider":"zephyr-native-sim","board":"native_sim/native/64",
             "zephyr_commit":commit,"manifest_sha256":manifest_sha,"native_binary_sha256":native_sha,
             "host_binary_sha256":host_sha,"source_commit":observations["0-nominal"]["source_commit"],
             "observations":observations,"native_repetitions":2,"comparison":"exact independent seeded oracle and host match",
             "qualification_asserted":False,"limits":"Three fixed seeds and four benign scenarios. No physical timing or random coverage."}
    (output/"comparison.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("native","host","commit","manifest","output"):p.add_argument(name)
    a=p.parse_args();execute(a.native,a.host,a.commit,a.manifest,a.output)
if __name__=="__main__":main()
