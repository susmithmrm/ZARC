# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Bounded host workload measurements; not MCU timing, power or WCET."""
import argparse
import json
from pathlib import Path
import platform
import resource
from statistics import median
import subprocess
import time
from lab_recording import SCENARIOS,digest,require
from reference_lab import run,ROOT

def measure(binary,repetitions=20,budget_ms=1000):
    require(type(repetitions) is int and 1<=repetitions<=1000,"repetition bound")
    require(type(budget_ms) is int and 1<=budget_ms<=10000,"exploratory process budget")
    binary=Path(binary).resolve();sha=digest(binary)
    baseline={s:run(binary,s) for s in SCENARIOS}
    times=[];misses=0
    before=resource.getrusage(resource.RUSAGE_CHILDREN)
    start=time.perf_counter_ns()
    for i in range(repetitions):
        scenario=SCENARIOS[i%len(SCENARIOS)]
        t=time.perf_counter_ns()
        result=run(binary,scenario)
        elapsed=time.perf_counter_ns()-t
        require(result==baseline[scenario],"nonrepeatable workload")
        times.append(elapsed);misses+=elapsed>budget_ms*1000000
        require(time.perf_counter_ns()-start<120*10**9,"overall measurement deadline")
    after=resource.getrusage(resource.RUSAGE_CHILDREN)
    ordered=sorted(times);n=len(times)
    require(digest(binary)==sha,"binary changed")
    return {"schema":1,"profile":"linux-host-process-reference","source_commit":baseline["nominal"]["source_commit"],
            "binary_sha256":sha,"platform":platform.platform(),"python":platform.python_version(),
            "workload":"reference_lab.run including subprocess startup, git and validation",
            "repetitions":n,"samples_ns":times,"min_ns":ordered[0],"median_ns":median(times),
            "p95_nearest_rank_ns":ordered[(95*n+99)//100-1],"max_observed_ns":ordered[-1],
            "observed_range_ns":ordered[-1]-ordered[0],"exploratory_budget_ms":budget_ms,"misses":misses,
            "elapsed_ns":time.perf_counter_ns()-start,
            "child_cpu_seconds":after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime,
            "child_maxrss_process_highwater_kib":after.ru_maxrss,
            "executable_file_bytes":binary.stat().st_size,
            "unmeasured":["MCU boot","MCU latency","MCU RAM","MCU flash","power","sleep/wake","instrument uncertainty"],
            "qualification_asserted":False,"limits":"Linux host exploratory sample, not WCET, endurance acceptance or approved budget."}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("binary",type=Path)
    p.add_argument("--repetitions",type=int,default=20);p.add_argument("--budget-ms",type=int,default=1000)
    a=p.parse_args();print(json.dumps(measure(a.binary,a.repetitions,a.budget_ms),indent=2,allow_nan=False))
if __name__=="__main__":main()
