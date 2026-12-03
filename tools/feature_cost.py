# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Measure paired Linux host feature variants built from the same fixture.

Trusted locally built executables only. Not a competitive or embedded benchmark.
"""
import argparse
import json
from pathlib import Path
import platform
import resource
import subprocess
import time
from statistics import median
from lab_recording import require,digest
from feature_isolation import inspect,MARKER
from reference_lab import ROOT

CACHE_KEYS=("CMAKE_BUILD_TYPE","CMAKE_C_COMPILER","CMAKE_C_FLAGS","CMAKE_C_FLAGS_RELEASE",
            "CMAKE_EXE_LINKER_FLAGS","CMAKE_EXE_LINKER_FLAGS_RELEASE","CMAKE_HOME_DIRECTORY")
def cache(binary):
    p=Path(binary).with_name("CMakeCache.txt")
    require(p.is_file() and 0<p.stat().st_size<=1024*1024,"CMake cache")
    rows={}
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.startswith(("#","//")) or "=" not in line or ":" not in line.split("=",1)[0]:continue
        key,value=line.split("=",1);key=key.split(":",1)[0]
        if key in CACHE_KEYS or key=="ZARC_FIXTURE_OBSERVATION_TAG":
            require(key not in rows,"duplicate cache key");rows[key]=value
    require(set(rows)==set(CACHE_KEYS)|{"ZARC_FIXTURE_OBSERVATION_TAG"},"cache comparison keys")
    return rows,digest(p)

def elf_sections(path):
    lines=subprocess.check_output(["size","-B",str(path)],text=True,timeout=10).splitlines()
    require(len(lines)==2 and lines[0].split()[:3]==["text","data","bss"],"GNU size format")
    parts=lines[1].split()
    require(len(parts)>=6 and all(x.isdecimal() for x in parts[:4]),"section sizes")
    text,data,bss,total=map(int,parts[:4]);require(text+data+bss==total,"section total")
    return {"text_bytes":text,"data_bytes":data,"bss_bytes":bss,"total_bytes":total}

def stats(values):
    require(bool(values) and all(type(x) is int for x in values),"sample inventory")
    ordered=sorted(values)
    return {"min":ordered[0],"median":median(ordered),"p95_nearest_rank":ordered[(95*len(ordered)+99)//100-1],
            "max":ordered[-1],"observed_range":ordered[-1]-ordered[0]}

def sample(path,enabled):
    before=resource.getrusage(resource.RUSAGE_CHILDREN)
    start=time.perf_counter_ns()
    result=subprocess.run([str(path)],capture_output=True,timeout=5,check=True)
    wall=time.perf_counter_ns()-start
    after=resource.getrusage(resource.RUSAGE_CHILDREN)
    require(not result.stderr and result.stdout.splitlines()==([b"CORE_ORACLE_OK",MARKER] if enabled else [b"CORE_ORACLE_OK"]),"feature oracle")
    cpu=round(((after.ru_utime-before.ru_utime)+(after.ru_stime-before.ru_stime))*1e9)
    require(wall>=0 and cpu>=0,"clock")
    return {"wall_ns":wall,"child_cpu_ns":cpu}

def measure(off,on,pairs=100):
    require(type(pairs) is int and 10<=pairs<=500,"pair count")
    paths={"off":Path(off).resolve(),"on":Path(on).resolve()}
    require(paths["off"]!=paths["on"],"distinct binaries")
    facts={k:inspect(p,k=="on") for k,p in paths.items()}
    co,do=cache(paths["off"]);cn,dn=cache(paths["on"])
    require(co.pop("ZARC_FIXTURE_OBSERVATION_TAG")=="OFF" and cn.pop("ZARC_FIXTURE_OBSERVATION_TAG")=="ON" and
            co==cn and co["CMAKE_BUILD_TYPE"]=="Release","matched declared build inputs")
    revision=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    require(not subprocess.check_output(["git","status","--porcelain","--untracked-files=no"],cwd=ROOT,text=True).strip(),"tracked changes")
    sections={k:elf_sections(p) for k,p in paths.items()}
    for k,p in paths.items():
        for _ in range(5):sample(p,k=="on")
    samples=[]
    start=time.perf_counter_ns()
    for i in range(pairs):
        order=("off","on") if i%2==0 else ("on","off")
        row={"pair":i,"order":list(order)}
        for k in order:row[k]=sample(paths[k],k=="on")
        samples.append(row)
        require(time.perf_counter_ns()-start<=120*10**9,"measurement deadline")
    require(all(digest(paths[k])==facts[k]["binary_sha256"] for k in paths),"binary changed")
    require(cache(paths["off"])[1]==do and cache(paths["on"])[1]==dn,"cache changed")
    metrics=("wall_ns","child_cpu_ns")
    result={k:{m:stats([s[k][m] for s in samples]) for m in metrics} for k in paths}
    result["paired_on_minus_off"]={m:stats([s["on"][m]-s["off"][m] for s in samples]) for m in metrics}
    return {"schema":1,"source_commit":revision,"platform":platform.platform(),"build_inputs":co,
            "cache_sha256":{"off":do,"on":dn},"compiler_version":subprocess.check_output([co["CMAKE_C_COMPILER"],"--version"],text=True,timeout=5),
            "variants":facts,"gnu_size_sections":sections,
            "section_delta_on_minus_off":{k:sections["on"][k]-sections["off"][k] for k in sections["off"]},
            "file_delta_bytes":facts["on"]["bytes"]-facts["off"]["bytes"],"pairs":pairs,"samples":samples,
            "statistics":result,"clock_resolution_ns":round(time.get_clock_info("perf_counter").resolution*1e9),
            "unmeasured":["per-process peak RAM","embedded flash","embedded RAM","power","energy","calibrated uncertainty"],
            "comparison_scope":"Same local host fixture and mandatory core oracle; feature-on includes extra output bytes.",
            "limits":"Exploratory paired process startup plus execution/output capture, child CPU via cumulative resource delta, GNU size sections not physical memory. Observed ranges are not confidence intervals. No independent baseline or superiority claim.",
            "qualification_asserted":False,"independent_review":"OPEN"}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("off",type=Path);p.add_argument("on",type=Path)
    p.add_argument("--pairs",type=int,default=100);a=p.parse_args()
    print(json.dumps(measure(a.off,a.on,a.pairs),indent=2,allow_nan=False))
if __name__=="__main__":main()
