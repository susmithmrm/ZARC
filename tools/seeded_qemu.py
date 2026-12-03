# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Compare actual repeated seeded QEMU/Twister runs to the host and shared independent oracle."""
import argparse
import json
from pathlib import Path
import re
from lab_recording import require,digest,loads
from qemu_replay import BOARD_IDENTITIES,read_log
from seeded_native import parse_output
from seeded_reference import run

SUITE="zarc.seeded.replay"
def select(report):
    require(type(report) is dict and type(report.get("testsuites")) is list,"Twister report")
    suites=[r for r in report["testsuites"] if type(r) is dict and r.get("name")==SUITE]
    require(len(suites)==1,"one seeded suite required")
    s=suites[0]
    require(s.get("platform") in BOARD_IDENTITIES and s.get("status")=="passed","executed passing QEMU suite required")
    cases=s.get("testcases")
    require(type(cases) is list and bool(cases) and all(type(c) is dict and c.get("status")=="passed" for c in cases),"executed passing test cases required")
    return s

def collect(root):
    root=Path(root);rp=root/"twister.json"
    require(0<rp.stat().st_size<=1024*1024,"report size")
    suite=select(loads(rp.read_text(encoding="utf-8")))
    logs=list(root.rglob("handler.log"));require(len(logs)==1,"exactly one execution log")
    log=logs[0];images=list(log.parent.rglob("zephyr.elf"));require(len(images)==1,"exactly one executed ELF")
    raw=read_log(log)
    require("PROJECT EXECUTION SUCCESSFUL" in raw,"successful project marker")
    frames=parse_output(raw)
    return frames,{"board":suite["platform"],"elf_sha256":digest(images[0]),"log_sha256":digest(log),
                   "twister_report_sha256":digest(rp)},log,rp

def compare(first,second,host,commit,manifest,output):
    host,manifest,output=map(Path,(host,manifest,output))
    require(re.fullmatch(r"[a-f0-9]{40}",commit) is not None and not output.exists(),"source or output identity")
    host_sha=digest(host);manifest_sha=digest(manifest)
    a,ai,al,ar=collect(first);b,bi,bl,br=collect(second)
    require(ai["board"]==bi["board"] and a==b,"QEMU repeat mismatch")
    # Independent host build and expected_inputs oracle already checked by seeded_reference.run.
    observations={}
    for (seed,s),frames in a.items():
        expected=run(host,seed,s)
        require(expected["frames"]==frames,"host/QEMU seeded oracle mismatch")
        observations[f"{seed}-{s}"]=expected
    require(digest(host)==host_sha and digest(manifest)==manifest_sha,"input identity changed")
    revisions={x["source_commit"] for x in observations.values()}
    require(len(revisions)==1,"mixed host source")
    output.mkdir()
    for i,log,report in ((1,al,ar),(2,bl,br)):
        (output/f"handler-{i}.log").write_bytes(log.read_bytes())
        (output/f"twister-{i}.json").write_bytes(report.read_bytes())
    (output/"zephyr-frozen.yml").write_bytes(manifest.read_bytes())
    result={"schema":1,"provider":"upstream-qemu-zephyr","source_commit":revisions.pop(),
            "zephyr_commit":commit,"manifest_sha256":manifest_sha,"host_binary_sha256":host_sha,
            "runs":[ai,bi],"observations":observations,"comparison":"exact repeated seeded host oracle match",
            "qualification_asserted":False,"limits":"Three fixed seeds, four scenarios, emulated Cortex-M3. No physical timing or random coverage. Separate builds may have distinct ELF hashes."}
    (output/"comparison.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("first","second","host","commit","manifest","output"):p.add_argument(name)
    a=p.parse_args();compare(a.first,a.second,a.host,a.commit,a.manifest,a.output)
if __name__=="__main__":main()
