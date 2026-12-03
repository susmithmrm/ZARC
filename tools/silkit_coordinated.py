# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Bounded coordinated SIL Kit fixture; actual received samples drive C execution."""
import argparse
import json
from pathlib import Path
import subprocess
import time
from lab_recording import SCENARIOS, digest, loads, require
from reference_lab import run, verify_oracle
from seeded_reference import run as run_seeded
from seeded_native import SEEDS
from lab_recording import validate_frames

PREFIX="ZARC_SYNC_FRAME "
def compare(raw,host):
    require(len(raw.encode("utf-8"))<=1024*1024,"coordinated output size")
    frames=[]; virtual=[]; complete=False
    for line in raw.splitlines():
        if line.startswith(PREFIX):
            require(not complete and len(frames)<5,"unexpected frame")
            row=loads(line[len(PREFIX):])
            require(type(row) is dict and "silkit_virtual_ms" in row,"virtual timestamp")
            t=row.pop("silkit_virtual_ms")
            require(type(t) is int and t==10*(len(frames)+1),"virtual step order")
            virtual.append(t);frames.append(row)
        elif line=="ZARC_SYNC_COMPLETE ecu":
            require(not complete,"duplicate completion");complete=True
    require(complete,"missing ECU completion")
    if "seed" in host:
        validate_frames(frames)
    else:
        verify_oracle(frames,host["scenario"])
    require(frames==host["frames"],"SIL Kit ECU/host mismatch")
    return {"frames":frames,"silkit_virtual_ms":virtual}

def execute(registry,controller,participant,host,output,seeded=False):
    registry,controller,participant,host,output=map(lambda p:Path(p).resolve(),
                                                    (registry,controller,participant,host,output))
    require(not output.exists(),"new evidence directory required")
    output.mkdir()
    observations={}
    identities={k:digest(p) for k,p in (("registry",registry),("system_controller",controller),("participant",participant),("host_binary",host))}
    revisions=set()
    cases=[(seed,s) for seed in SEEDS for s in SCENARIOS] if seeded else [(None,s) for s in SCENARIOS]
    for seed,scenario in cases:
        label=scenario if seed is None else f"{seed}-{scenario}"
        expected=run(host,scenario) if seed is None else run_seeded(host,seed,scenario)
        revisions.add(expected["source_commit"])
        args=[scenario] if seed is None else [scenario,str(seed)]
        repetitions=[]
        for repeat in range(2):
            root=output/f"{label}-{repeat}";root.mkdir()
            processes=[];logs=[]
            def start(name,args):
                stream=(root/(name+".log")).open("wb");logs.append(stream)
                p=subprocess.Popen(args,stdin=subprocess.DEVNULL,stdout=stream,
                                   stderr=subprocess.STDOUT,cwd=root);processes.append(p)
                return p
            try:
                ready=root/"registry.yml"
                reg=start("registry",[str(registry),"--listen-uri","silkit://127.0.0.1:8500",
                                      "--generate-configuration",str(ready)])
                deadline=time.monotonic()+10
                while not ready.exists():
                    require(reg.poll() is None and time.monotonic()<deadline,"registry not ready")
                    time.sleep(.1)
                sensor=start("sensor",[str(participant),"sensor",*args])
                ecu=start("ecu",[str(participant),"ecu",*args])
                control=start("system",[str(controller),"--connect-uri","silkit://127.0.0.1:8500",
                                        "ZARC-sensor","ZARC-ecu"])
                require(ecu.wait(timeout=55)==0 and sensor.wait(timeout=15)==0 and
                        control.wait(timeout=15)==0,"coordinated process failure")
            finally:
                for p in reversed(processes):
                    if p.poll() is None:
                        p.terminate()
                        try:p.wait(timeout=5)
                        except subprocess.TimeoutExpired:p.kill();p.wait()
                for stream in logs:stream.close()
            require("ZARC_SYNC_COMPLETE sensor" in (root/"sensor.log").read_text(encoding="utf-8"),
                    "missing sensor completion")
            record=compare((root/"ecu.log").read_text(encoding="utf-8"),expected)
            repetitions.append(record)
            (root/"comparison.json").write_text(json.dumps(record,indent=2)+"\n",encoding="utf-8")
        require(repetitions[0]==repetitions[1],"repeat mismatch")
        observations[label]=repetitions[0]
    require(len(revisions)==1,"mixed source revision")
    require(all(digest(p)==identities[k] for k,p in (("registry",registry),("system_controller",controller),("participant",participant),("host_binary",host))),"binary identity changed")
    report={"schema":1,"provider":"upstream SIL Kit 5.0.7","registry_sha256":digest(registry),
            "system_controller_sha256":digest(controller),"participant_sha256":digest(participant),
            "source_commit":revisions.pop(),"host_binary_sha256":digest(host),
            "virtual_step_ms":10,"delivery_delay_ms":10,"repetitions":2,"observations":observations,
            "qualification_asserted":False,"limitations":"Two software participants; fixed synthetic stimulus. Fixture logical controller time is one virtual step behind delivery; no physical latency or vehicle network claim."}
    if seeded:
        report.update(profile="seeded-lcg32-v1",seeds=list(SEEDS),limitations="Two coordinated software participants and three fixed seeds/four scenarios. Exact host oracle; no physical timing or random coverage.")
    (output/"comparison.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("registry","system_controller","participant","host","output"):p.add_argument(name,type=Path)
    p.add_argument("--seeded",action="store_true")
    a=p.parse_args()
    execute(a.registry,a.system_controller,a.participant,a.host,a.output,seeded=a.seeded)
if __name__=="__main__":main()
