# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Run two separate local SIL Kit participants against actual recorded output."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import time
from lab_recording import load,digest,require

def compare(original,received):
    require(digest(original)==digest(received),"record bytes changed in transport")
    require(load(original)==load(received),"record semantics changed in transport")

def execute(registry,participant,record,output):
    registry,participant,record,output=map(lambda p:Path(p).resolve(),(registry,participant,record,output))
    source=load(record); before=digest(record)
    require(not output.exists(),"new evidence directory required")
    with tempfile.TemporaryDirectory(prefix="zarc-silkit-") as directory:
        root=Path(directory); received=root/"received.json"
        with (root/"registry.log").open("wb") as reglog, (root/"observer.log").open("wb") as obslog, (root/"producer.log").open("wb") as prodlog:
            processes=[]
            try:
                reg=subprocess.Popen([str(registry),"--listen-uri","silkit://127.0.0.1:8500"],stdout=reglog,stderr=subprocess.STDOUT,cwd=root)
                processes.append(reg)
                time.sleep(2)
                require(reg.poll() is None,"registry stopped")
                obs=subprocess.Popen([str(participant),"observer",str(record),str(received)],stdout=obslog,stderr=subprocess.STDOUT,cwd=root)
                processes.append(obs)
                prod=subprocess.Popen([str(participant),"producer",str(record),str(root/"unused")],stdout=prodlog,stderr=subprocess.STDOUT,cwd=root)
                processes.append(prod)
                require(prod.wait(timeout=45)==0 and obs.wait(timeout=45)==0,"participant failure")
                require(reg.poll() is None and digest(record)==before,"registry/source changed")
                compare(record,received)
            finally:
                for p in reversed(processes):
                    if p.poll() is None:
                        p.terminate()
                        try:p.wait(timeout=5)
                        except subprocess.TimeoutExpired:p.kill();p.wait()
        output.mkdir()
        for name in ("received.json","registry.log","observer.log","producer.log"):
            (output/name).write_bytes((root/name).read_bytes())
        report={"schema":1,"provider":"SIL Kit","selected_version":"5.0.7",
                "registry_sha256":digest(registry),"participant_sha256":digest(participant),
                "recording_sha256":before,"source_commit":source["source_commit"],
                "source_binary_sha256":source["binary_sha256"],"scenario":source["scenario"],
                "transport":"two-process pub/sub","clock":"recorded-logical-ms",
                "qualification_asserted":False,"limitations":"Autonomous recorded-data transfer; no virtual-time synchronization or distributed ECU execution."}
        (output/"comparison.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
        return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("registry","participant","record","output"):p.add_argument(name,type=Path)
    a=p.parse_args()
    execute(a.registry,a.participant,a.record,a.output)
if __name__=="__main__":main()
