# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Reconcile trusted same-run seeded artifacts without executing downloaded binaries."""
import argparse
import json
from pathlib import Path
from lab_recording import SCENARIOS,require,validate_frames
from provider_evidence import read_json,hex_id
from seeded_native import SEEDS,parse_output
from seeded_reference import expected_inputs
from reference_lab import EXPECTED
from silkit_coordinated import compare as compare_silkit
from qemu_replay import read_log
from seeded_qemu import select
from scoped_evidence import canonical,sha

CASES={f"{seed}-{s}":(seed,s) for seed in SEEDS for s in SCENARIOS}
def oracle(key,frames):
    validate_frames(frames)
    seed,s=CASES[key];inputs=expected_inputs(seed,s);demand,fault=EXPECTED[s]
    require(len(frames)==len(inputs),"seeded frame count")
    for i,(f,stimulus) in enumerate(zip(frames,inputs)):
        require(all(f[k]==v for k,v in stimulus.items()) and f["simulated_demand_permille"]==demand[i] and f["fault"]==fault[i],"seeded oracle mismatch: "+key)
    return frames

def report(path,revision,provider):
    r,d=read_json(path)
    require(type(r) is dict and r.get("schema")==1 and r.get("source_commit")==revision and
            r.get("qualification_asserted") is False and r.get("provider")==provider,"provider identity or scope")
    require(hex_id(r.get("host_binary_sha256"),64),"host binary identity")
    return r,d

def records(r):
    obs=r.get("observations")
    require(type(obs) is dict and set(obs)==set(CASES),"host observation inventory")
    for key,o in obs.items():
        seed,s=CASES[key]
        require(o.get("seed")==seed and o.get("scenario")==s and o.get("generator")=="lcg32-v1" and
                o.get("source_commit")==r["source_commit"] and o.get("binary_sha256")==r["host_binary_sha256"] and
                o.get("qualification_asserted") is False,"host record identity")
        oracle(key,o["frames"])
    return {k:o["frames"] for k,o in obs.items()}

def raw_frames(path,success=False):
    raw=read_log(Path(path))
    if success:require("PROJECT EXECUTION SUCCESSFUL" in raw,"execution success marker")
    return {f"{seed}-{s}":oracle(f"{seed}-{s}",f) for (seed,s),f in parse_output(raw).items()}

def bounded_text(path):
    with Path(path).open("rb") as f:raw=f.read(1048577)
    require(0<len(raw)<=1048576,"log bound")
    return raw.decode("utf-8")

def collect(root,revision):
    require(hex_id(revision,40),"expected source revision")
    root=Path(root);n=root/"seeded-native-evidence";q=root/"seeded-qemu-evidence"
    rr=root/"seeded-renode-evidence";s=root/"seeded-silkit-evidence"
    nr,nd=report(n/"comparison.json",revision,"zephyr-native-sim")
    ref=records(nr)
    require(nr.get("native_repetitions")==2 and nr.get("board")=="native_sim/native/64" and
            hex_id(nr.get("native_binary_sha256"),64),"native scope")
    for i in range(2):require(raw_frames(n/f"native-{i}.txt")==ref,"native raw log mismatch")
    qr,qd=report(q/"comparison.json",revision,"upstream-qemu-zephyr")
    require(records(qr)==ref and type(qr.get("runs")) is list and len(qr["runs"])==2,"QEMU host oracle or repetitions")
    for i,run in enumerate(qr["runs"],1):
        rp,rd=read_json(q/f"twister-{i}.json");suite=select(rp)
        log=q/f"handler-{i}.log"
        require(run["board"]==suite["platform"] and hex_id(run.get("elf_sha256"),64) and
                run["twister_report_sha256"]==rd and run["log_sha256"]==sha(log.read_bytes()),"QEMU artifact identity")
        require(raw_frames(log,True)==ref,"QEMU raw log mismatch")
    renode=[];rdig=[]
    for i in (1,2):
        d=rr/f"renode-seeded-{i}";r,h=report(d/"comparison.json",revision,"upstream-renode")
        require(r.get("profile")=="seeded-lcg32-v1" and r.get("board")=="stm32f4_disco" and
                hex_id(r.get("elf_sha256"),64),"Renode scope")
        require(r.get("frames")==ref and raw_frames(d/"uart.log",True)==ref,"Renode mismatch")
        require(r["uart_sha256"]==sha((d/"uart.log").read_bytes()),"Renode UART identity")
        renode.append(r);rdig.append(h)
    require(all(renode[0][k]==renode[1][k] for k in ("elf_sha256","host_binary_sha256","zephyr_commit","manifest_sha256")),"Renode repeated input identity")
    sr,sd=report(s/"comparison.json",revision,"upstream SIL Kit 5.0.7")
    require(sr.get("profile")=="seeded-lcg32-v1" and sr.get("seeds")==list(SEEDS) and
            sr.get("repetitions")==2 and sr.get("virtual_step_ms")==10 and sr.get("delivery_delay_ms")==10 and
            all(hex_id(sr.get(k),64) for k in ("registry_sha256","system_controller_sha256","participant_sha256")),"SIL Kit scope")
    require(set(sr["observations"])==set(CASES),"SIL Kit inventory")
    for key,frames in ref.items():
        seed,scenario=CASES[key]
        for i in range(2):
            d=s/f"{key}-{i}"
            require("ZARC_SYNC_COMPLETE sensor" in bounded_text(d/"sensor.log"),"sensor completion")
            actual=compare_silkit(bounded_text(d/"ecu.log"),{"seed":seed,"scenario":scenario,"frames":frames})
            require(actual==sr["observations"][key],"SIL Kit raw mismatch")
    manifests=[(nr,n/"manifest.yml"),(qr,q/"zephyr-frozen.yml")]+[(r,rr/f"renode-seeded-{i}"/"zephyr-frozen.yml") for i,r in enumerate(renode,1)]
    for r,p in manifests:
        require(hex_id(r.get("zephyr_commit"),40) and r.get("manifest_sha256")==sha(p.read_bytes()),"Zephyr manifest identity")
    require(len({r["zephyr_commit"] for r,p in manifests})==1,"mixed Zephyr source")
    return {"schema":1,"source_commit":revision,"seeds":list(SEEDS),"scenario_count":len(CASES),
            "frames_per_provider_repetition":sum(map(len,ref.values())),"oracle_sha256":sha(canonical(ref)),
            "providers":{"native":{"report_sha256":nd,"host_binary_sha256":nr["host_binary_sha256"]},
                         "qemu":{"report_sha256":qd,"host_binary_sha256":qr["host_binary_sha256"]},
                         "renode":{"report_sha256":rdig,"host_binary_sha256":renode[0]["host_binary_sha256"]},
                         "silkit":{"report_sha256":sd,"host_binary_sha256":sr["host_binary_sha256"]}},
            "zephyr_manifest_sha256":[r["manifest_sha256"] for r,p in manifests],
            "comparison":"Exact same-revision independent seeded oracle and raw provider logs, two repetitions",
            "qualification_asserted":False,"independent_review":"OPEN",
            "limits":"Trusted same-run CI artifacts; distinct host build digests preserved. No authentication, physical timing, integrated feedback or qualification."}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("root",type=Path);p.add_argument("revision")
    a=p.parse_args();print(json.dumps(collect(a.root,a.revision),indent=2))
if __name__=="__main__":main()
