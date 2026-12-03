# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Extract scoped link-time memory extent from actual trusted board ELF/map artifacts.

Use upstream GNU readelf rather than implementing an ELF decoder.
Never infer physical capacity, runtime high-water use, or RT-012 acceptance.
"""
import argparse
import json
from pathlib import Path
import re
import subprocess
from lab_recording import require,digest
from native_build_facts import inspect,text

MAX_ADDR=2**32
REGIONS=("FLASH","RAM")
HEX=r"0x[0-9a-fA-F]+"

def linker_regions(raw):
    require(type(raw) is str and len(raw)<=16*1024*1024,"linker map bound")
    lines=raw.splitlines()
    starts=[i for i,line in enumerate(lines) if line.strip()=="Memory Configuration"]
    require(len(starts)==1,"GNU linker memory configuration")
    result={}
    found_header=False
    for line in lines[starts[0]+1:]:
        stripped=line.strip()
        if stripped.startswith("Name") and "Origin" in stripped and "Length" in stripped:
            require(not found_header,"duplicate map header");found_header=True;continue
        if not stripped:continue
        if not found_header:raise ValueError("missing memory configuration header")
        if stripped.startswith("Linker script and memory map"):break
        fields=stripped.split()
        if fields[0] not in REGIONS:continue
        require(len(fields)>=3 and fields[0] not in result and
                all(re.fullmatch(HEX,x) for x in fields[1:3]),"linker region row")
        start,size=map(lambda x:int(x,16),fields[1:3])
        require(0<=start<MAX_ADDR and 0<size<=MAX_ADDR-start,"linker region bounds")
        result[fields[0]]={"origin":start,"bytes":size}
    require(set(result)==set(REGIONS),"selected FLASH/RAM linker regions missing")
    a,b=(result[k] for k in REGIONS)
    require(a["origin"]+a["bytes"]<=b["origin"] or b["origin"]+b["bytes"]<=a["origin"],"overlapping selected regions")
    return result

def load_segments(raw):
    require(type(raw) is str and len(raw)<=1048576,"readelf output bound")
    records=[]
    for line in raw.splitlines():
        fields=line.split()
        if not fields or fields[0]!="LOAD":continue
        require(len(fields)>=7 and len(records)<128 and all(re.fullmatch(HEX,x) for x in fields[1:6]),"LOAD segment schema")
        offset,virtual,physical,filesz,memsz=map(lambda x:int(x,16),fields[1:6])
        require(0<=virtual<MAX_ADDR and 0<=physical<MAX_ADDR and 0<=filesz<=memsz and
                virtual+memsz<=MAX_ADDR and physical+filesz<=MAX_ADDR,"LOAD segment bounds")
        records.append({"offset":offset,"virtual":virtual,"physical":physical,
                        "file_bytes":filesz,"memory_bytes":memsz})
    require(bool(records),"no loadable segments")
    return records

def extent(region,intervals):
    start=region["origin"];end=start+region["bytes"]
    require(all(start<=a<b<=end for a,b in intervals),"interval outside selected region")
    merged=[]
    for a,b in sorted(intervals):
        if merged and a<=merged[-1][1]:merged[-1][1]=max(merged[-1][1],b)
        else:merged.append([a,b])
    occupied=sum(b-a for a,b in merged)
    high=max((b-start for a,b in merged),default=0)
    return {"linker_region_bytes":region["bytes"],"origin":start,"union_bytes":occupied,
            "extent_from_region_origin_bytes":high,"extent_remaining_bytes":region["bytes"]-high,
            "extent_remaining_permille":1000*(region["bytes"]-high)//region["bytes"],
            "intervals":merged}

def summarize(regions,segments):
    intervals={k:[] for k in REGIONS};unresolved=[]
    def select(start,size):
        if size==0:return None
        found=[k for k,r in regions.items() if r["origin"]<=start and start+size<=r["origin"]+r["bytes"]]
        return found[0] if len(found)==1 else "UNALLOCATED"
    for i,s in enumerate(segments):
        v=select(s["virtual"],s["memory_bytes"])
        p=select(s["physical"],s["file_bytes"])
        if v=="UNALLOCATED":unresolved.append({"segment":i,"range":"VIRTUAL_MEMORY"})
        elif v is not None:intervals[v].append((s["virtual"],s["virtual"]+s["memory_bytes"]))
        if p=="UNALLOCATED":unresolved.append({"segment":i,"range":"PHYSICAL_FILE_IMAGE"})
        elif p is not None:intervals[p].append((s["physical"],s["physical"]+s["file_bytes"]))
    require(all(intervals[k] for k in REGIONS),"selected region missing load segment")
    return {"regions":{k:extent(regions[k],intervals[k]) for k in REGIONS},
            "unresolved_ranges":unresolved,"scope":"Selected linker regions; overlapping ranges counted once",
            "complete_load_range_classification":not unresolved,"runtime_high_water":"NOT RUN",
            "reserved_nonloadable_memory_review":"OPEN","approved_budget":"OPEN",
            "RT-012":"OPEN","qualification_asserted":False}

def measure(root):
    root=Path(root);facts=inspect(root)
    elf=root/"zephyr.elf";linkmap=root/"zephyr.map"
    raw=subprocess.check_output(["readelf","-lW",str(elf)],text=True,timeout=10)
    segments=load_segments(raw)
    require(all(s["offset"]+s["file_bytes"]<=elf.stat().st_size for s in segments),"segment file range")
    report=summarize(linker_regions(text(linkmap,16*1024*1024)),segments)
    require(digest(elf)==facts["artifact_sha256"]["zephyr.elf"] and
            digest(linkmap)==facts["artifact_sha256"]["zephyr.map"],"changed build artifacts")
    report.update(schema=1,board=facts["board"],source_commit=facts["source_commit"],
                  zephyr_commit=facts["zephyr_commit"],artifact_sha256=facts["artifact_sha256"],
                  readelf_version=subprocess.check_output(["readelf","--version"],text=True,timeout=5).splitlines()[0],
                  load_segments=segments,physical_execution="NOT RUN",
                  limits="Linker-declared region sizes and ELF load ranges only. No full physical capacity, runtime stack/pool high-water, reserved-section review, or accepted headroom claim.")
    return report,raw

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("root",type=Path);a=p.parse_args()
    result,raw=measure(a.root)
    (a.root/"readelf-load-segments.txt").write_text(raw,encoding="utf-8")
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
