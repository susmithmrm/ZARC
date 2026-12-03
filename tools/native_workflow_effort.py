# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Measure an exploratory, matched native repeat-verification workload.

Both paths execute the same trusted local Zephyr and host binaries. The direct
path uses the shared independent oracle; it is not an independent supplier
baseline. No human effort or product qualification is inferred.
"""
import argparse
import contextlib
import io
import json
from pathlib import Path
import platform
import re
import subprocess
import time
from statistics import median
from lab_recording import SCENARIOS,digest,require,load
from native_replay import parse_output,run_native
from reference_lab import run,ROOT
from scoped_evidence import canonical,sha

def stats(values):
    ordered=sorted(values)
    require(bool(ordered),"empty measurement")
    return {"minimum_ns":ordered[0],"median_ns":median(ordered),
            "p95_nearest_rank_ns":ordered[(95*len(ordered)+99)//100-1],
            "maximum_ns":ordered[-1],"observed_range_ns":ordered[-1]-ordered[0]}

def direct(native,host,output,identities,commit):
    start=time.perf_counter_ns()
    result=subprocess.run([str(native)],capture_output=True,text=True,timeout=30,check=True)
    provider_ns=time.perf_counter_ns()-start
    start=time.perf_counter_ns()
    observed=parse_output(result.stdout)
    parsing_ns=time.perf_counter_ns()-start
    start=time.perf_counter_ns()
    refs={s:run(host,s) for s in SCENARIOS}
    reference_ns=time.perf_counter_ns()-start
    start=time.perf_counter_ns()
    require(all(observed[s]==refs[s]["frames"] for s in SCENARIOS),"direct functional verdict")
    require(all(refs[s]["source_commit"]==commit and refs[s]["binary_sha256"]==identities["host"] for s in SCENARIOS),"host identity")
    output.mkdir()
    (output/"native-stdout.txt").write_text(result.stdout,encoding="utf-8")
    (output/"native-stderr.txt").write_text(result.stderr,encoding="utf-8")
    (output/"comparison.json").write_text(json.dumps({"source_commit":commit,"identity":identities,
         "frames":observed,"host_records":refs,"qualification_asserted":False},indent=2))
    report_ns=time.perf_counter_ns()-start
    return observed,{"provider_process_ns":provider_ns,"shared_oracle_parse_ns":parsing_ns,
        "host_reference_and_oracle_ns":reference_ns,"comparison_and_retention_ns":report_ns}

def trial(native,host,manifest,zephyr_commit,output,identities,commit,kind):
    t=time.perf_counter_ns()
    if kind=="direct":
        frames,parts=direct(native,host,output,identities,commit)
    else:
        with contextlib.redirect_stdout(io.StringIO()):
            run_native(native,host,zephyr_commit,manifest,output)
        frames={}
        for scenario in SCENARIOS:
            n=load(output/(scenario+".json"));h=load(output/(scenario+"-host.json"))
            require(n["frames"]==h["frames"] and n["source_commit"]==commit and h["source_commit"]==commit and
                    n["binary_sha256"]==identities["native"] and h["binary_sha256"]==identities["host"],"wrapper identity or functional verdict")
            frames[scenario]=n["frames"]
        parts=None
    wall=time.perf_counter_ns()-t
    require(all(digest(p)==identities[k] for k,p in (("native",native),("host",host),("manifest",manifest))),"input identity changed")
    return {"wall_ns":wall,"direct_nonoverlapping_task_ns":parts,"oracle_sha256":sha(canonical(frames)),
            "artifact_bytes":sum(p.stat().st_size for p in output.iterdir() if p.is_file()),
            "verdict":"MATCHED_LOGICAL_FRAMES"}

def measure(native,host,zephyr_commit,manifest,output,pairs):
    require(type(pairs) is int and 2<=pairs<=20,"pair count")
    native,host,manifest,output=map(lambda p:Path(p).resolve(),(native,host,manifest,output))
    require(re.fullmatch(r"[a-f0-9]{40}",zephyr_commit) is not None and not output.exists(),"revision or output")
    revision=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    require(not subprocess.check_output(["git","status","--porcelain","--untracked-files=no"],cwd=ROOT,text=True).strip(),"tracked changes")
    identities={k:digest(p) for k,p in (("native",native),("host",host),("manifest",manifest))}
    output.mkdir()
    (output/"zephyr-frozen.yml").write_bytes(manifest.read_bytes())
    # One warm-up pair; retain the raw data but exclude it from statistics.
    samples=[];start=time.perf_counter_ns();expected=None
    for i in range(-1,pairs):
        order=("direct","wrapper") if i%2==0 else ("wrapper","direct")
        row={"pair":i,"warmup":i==-1,"order":list(order)}
        for kind in order:
            row[kind]=trial(native,host,manifest,zephyr_commit,output/f"pair-{i+1}-{kind}",identities,revision,kind)
        a,b=row["direct"],row["wrapper"]
        require(a["oracle_sha256"]==b["oracle_sha256"],"functional equivalence")
        if expected is None:expected=a["oracle_sha256"]
        require(expected==a["oracle_sha256"],"repeat oracle")
        samples.append(row)
        require(time.perf_counter_ns()-start<180*10**9,"experiment deadline")
    retained=samples[1:]
    result={"schema":1,"source_commit":revision,"zephyr_commit":zephyr_commit,"identity":identities,
            "platform":platform.platform(),"python":platform.python_version(),"pairs":pairs,
            "workload":"Repeated native simulation of four fixed scenarios and exact host oracle",
            "role":"automated CI runner, not independent engineers",
            "predefined_protocol":"one warmup pair; alternate ordering; retain raw output; require equivalent logical verdict",
            "task_attribution":{"provider_process":"upstream Zephyr native_sim plus process startup/output capture",
                 "shared_oracle_parse":"project-specific reference output parser",
                 "host_reference_and_oracle":"host domain fixture and shared project verification together; not separable",
                 "comparison_and_retention":"project-specific comparison and direct artifact writing",
                 "wrapper":"combined execution and evidence packaging; no internal attribution claimed"},
            "samples":samples,"statistics":{k:stats([s[k]["wall_ns"] for s in retained]) for k in ("direct","wrapper")},
            "paired_wrapper_minus_direct":stats([s["wrapper"]["wall_ns"]-s["direct"]["wall_ns"] for s in retained]),
            "oracle_sha256":expected,"manual_effort":"NOT MEASURED","setup_effort":"NOT MEASURED",
            "independent_supplier_baseline":"OPEN","autosar_classic_baseline":"OPEN",
            "qualification_asserted":False,"independent_review":"OPEN",
            "limits":"Both paths reuse ZARC fixture and oracle. Wrapper writes richer evidence; output scope differs. No equivalent assurance or competitive productivity claim. Observed variation is not calibrated uncertainty."}
    (output/"effort.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("native","host","zephyr_commit","manifest","output"):p.add_argument(name)
    p.add_argument("--pairs",type=int,default=10);a=p.parse_args()
    measure(a.native,a.host,a.zephyr_commit,a.manifest,a.output,a.pairs)
if __name__=="__main__":main()
