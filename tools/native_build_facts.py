# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Extract scoped engineering facts from trusted local Zephyr build artifacts.

No inferred electrical wiring, physical measurements, or approval.
"""
import argparse
import json
from pathlib import Path
import re
import struct
import subprocess
import tempfile
from lab_recording import digest,require,loads
from engineering_facts import validate_fact

BOARDS=("nucleo_f446re","frdm_k64f")
def text(path,limit=8*1024*1024):
    path=Path(path)
    require(path.is_file() and not path.is_symlink() and 0<path.stat().st_size<=limit,"artifact bounds")
    return path.read_text(encoding="utf-8")
def kconfig(path):
    result={}
    for line in text(path).splitlines():
        if line.startswith("CONFIG_") and "=" in line:
            key,value=line.split("=",1)
            require(key not in result,"duplicate configuration key")
            result[key]=value
    return result
def inspect(root):
    root=Path(root)
    board=text(root/"board.txt",128).strip()
    require(board in BOARDS,"selected board")
    rev=text(root/"zarc-commit.txt",128).strip()
    zephyr=text(root/"zephyr-commit.txt",128).strip()
    require(all(re.fullmatch(r"[a-f0-9]{40}",v) for v in (rev,zephyr)),"source revisions")
    config=root/".config";dts=root/"zephyr.dts";elf=root/"zephyr.elf"
    values=kconfig(config)
    require(values.get("CONFIG_BOARD")==json.dumps(board),"board config mismatch")
    require(values.get("CONFIG_ZTEST")=="y" and values.get("CONFIG_PRINTK")=="y","fixture config")
    text(dts)
    require(elf.is_file() and not elf.is_symlink() and 52<=elf.stat().st_size<=64*1024*1024,"ELF bounds")
    with elf.open("rb") as f:header=f.read(52)
    require(header[:7]==b"\x7fELF\x01\x01\x01" and struct.unpack_from("<H",header,18)[0]==40,"expected ELF32 little-endian ARM")
    with tempfile.TemporaryDirectory() as d:
        dtb=Path(d)/"resolved.dtb"
        subprocess.run(["dtc","-I","dts","-O","dtb","-o",str(dtb),str(dts)],check=True,timeout=15,capture_output=True)
        def get(*args):
            return subprocess.check_output(["fdtget",*args[:2],str(dtb),*args[2:]],text=True,timeout=5).strip()
        model=get("-t","s","/","model")
        compatibles=get("-t","s","/","compatible").split()
        chosen=subprocess.check_output(["fdtget","-p",str(dtb),"/chosen"],text=True,timeout=5).splitlines()
        require(bool(model) and bool(compatibles) and len(chosen)==len(set(chosen)),"native device tree facts")
    sources={name:digest(root/name) for name in (".config","zephyr.dts","zephyr.elf","common-source-blobs.txt","zephyr-frozen.yml","CMakeCache.txt","zephyr.map")}
    facts=[]
    def add(key,value,source):
        row={"key":board+"."+key,"value":value,"unit":"none","source":"zephyr-build-"+source.replace(".","-"),
             "revision":sources[source],"owner":"platform-review"}
        validate_fact(row);facts.append(row)
    add("board",board,".config");add("ztest",True,".config");add("printk",True,".config")
    add("elf.machine","ARM","zephyr.elf");add("elf.class",32,"zephyr.elf")
    add("dt.model",model,"zephyr.dts");add("dt.compatible"," ".join(compatibles),"zephyr.dts")
    add("dt.console_chosen","zephyr,console" in chosen,"zephyr.dts")
    add("dt.sram_chosen","zephyr,sram" in chosen,"zephyr.dts")
    add("dt.flash_chosen","zephyr,flash" in chosen,"zephyr.dts")
    return {"schema":1,"board":board,"source_commit":rev,"zephyr_commit":zephyr,
            "artifact_sha256":sources,"facts":facts,"chosen_properties":sorted(chosen),
            "disposition":"BUILD_ONLY","physical_execution":"NOT RUN","qualification_asserted":False,
            "limits":"Selected resolved build facts only; no physical wiring, ownership, readiness or timing inference."}

def combine(roots):
    reports=[inspect(root) for root in roots]
    require(len(reports)==2 and {r["board"] for r in reports}==set(BOARDS),"two board inventory")
    for key in ("source_commit","zephyr_commit"):
        require(len({r[key] for r in reports})==1,"mixed revision")
    for key in ("common-source-blobs.txt","zephyr-frozen.yml"):
        require(len({r["artifact_sha256"][key] for r in reports})==1,"different common inputs")
    require(len({r["artifact_sha256"]["zephyr.elf"] for r in reports})==2,"distinct board binaries")
    return {"schema":1,"source_commit":reports[0]["source_commit"],"boards":sorted(reports,key=lambda r:r["board"]),
            "common_source_match":True,"physical_execution":"NOT RUN","qualification_asserted":False}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("roots",nargs="+",type=Path);a=p.parse_args()
    require(len(a.roots) in (1,2),"one or two board artifacts")
    print(json.dumps(inspect(a.roots[0]) if len(a.roots)==1 else combine(a.roots),indent=2))
if __name__=="__main__":main()
