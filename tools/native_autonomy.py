# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Verify actual native kernel-queue experiment against the independent host oracle."""
import argparse
import json
from pathlib import Path
import subprocess
from lab_recording import require,digest
from reference_lab import run,ROOT
from scoped_evidence import hexid

def verify(raw,reference):
    require(type(raw) is str and len(raw.encode("utf-8"))<=65536,"native log bound")
    frames=[];phases=[];complete=False
    for line in raw.splitlines():
        if line.startswith("ZARC_AUTONOMY_FRAME "):
            require(not complete and len(frames)<20,"frame inventory")
            v=line.split()
            require(len(v)==7,"frame schema")
            phase,generation,epoch,temp,demand,fault=map(int,v[1:])
            i=len(frames);p=i//5;f=reference[i%5]
            require((phase,generation,epoch,temp,demand,fault)==
                    (p,i,p+1,f["temperature_mc"],f["simulated_demand_permille"],f["fault"]),"actual controller oracle")
            frames.append({"phase":phase,"generation":generation,"epoch":epoch,"temperature_mc":temp,
                           "simulated_demand_permille":demand,"fault":fault})
        elif line.startswith("ZARC_AUTONOMY_PHASE "):
            require(not complete and len(phases)<4,"phase inventory")
            v=line.split();require(len(v)==7,"phase schema")
            p,online,admitted,dropped,received,purged=map(int,v[1:])
            require(p==len(phases) and len(frames)==(p+1)*5,"phase order")
            expected=(1,5,0,5,0) if p%2 else (0,2,3,0,2)
            require((online,admitted,dropped,received,purged)==expected,"queue accounting")
            phases.append({"phase":p,"observer_state":"LOCAL_CONSUMER_ONLINE" if online else "UNAVAILABLE",
                           "admitted":admitted,"dropped_full":dropped,"received":received,"purged":purged})
        elif line=="ZARC_AUTONOMY_COMPLETE":
            require(not complete and len(frames)==20 and len(phases)==4,"completion inventory")
            complete=True
    require(complete and "PROJECT EXECUTION SUCCESSFUL" in raw,"successful native execution required")
    return {"frames":frames,"phases":phases}

def execute(native,host,zephyr_commit,manifest,output):
    native,host,manifest,output=map(Path,(native,host,manifest,output))
    require(hexid(zephyr_commit,40) and not output.exists(),"input identity")
    native=native.resolve()
    identities={k:digest(p) for k,p in (("native",native),("host",host),("manifest",manifest))}
    ref=run(host,"nominal")
    require(ref["binary_sha256"]==identities["host"],"host identity")
    output.mkdir()
    results=[]
    for i in range(2):
        completed=subprocess.run([str(native)],capture_output=True,text=True,timeout=30,check=True)
        results.append(verify(completed.stdout,ref["frames"]))
        (output/f"native-{i}.txt").write_text(completed.stdout,encoding="utf-8")
        (output/f"native-{i}-stderr.txt").write_text(completed.stderr,encoding="utf-8")
    require(results[0]==results[1],"repeat mismatch")
    require(all(digest(p)==identities[k] for k,p in (("native",native),("host",host),("manifest",manifest))),"changed inputs")
    (output/"zephyr-frozen.yml").write_bytes(manifest.read_bytes())
    report={"schema":1,"source_commit":ref["source_commit"],"zephyr_commit":zephyr_commit,
            "identities":identities,"board":"native_sim/native/64","repetitions":2,"queue_capacity":2,
            "result":results[0],"physical_link":"NOT PRESENT","physical_execution":"NOT RUN",
            "qualification_asserted":False,"independent_review":"OPEN",
            "limits":"Actual Zephyr local kernel queue, separate contexts, synthetic observations. No host network, physical link, measured deadline or control qualification."}
    (output/"comparison.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("native","host","zephyr_commit","manifest","output"):p.add_argument(k)
    a=p.parse_args();execute(a.native,a.host,a.zephyr_commit,a.manifest,a.output)
if __name__=="__main__":main()
