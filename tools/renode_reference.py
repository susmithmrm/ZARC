# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Execute the existing Zephyr reference ELF on an approved local Renode install.

Use only a trusted, locally built stm32f4_disco ELF and trusted Renode 1.16.0.
"""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from lab_recording import SCENARIOS, digest, require
from native_replay import parse_output
from reference_lab import run
from seeded_native import parse_output as parse_seeded
from seeded_reference import run as run_seeded

VERSION="1.16.0"
BOARD="stm32f4_disco"

def compare(raw, host_records):
    frames=parse_output(raw)
    require("PROJECT EXECUTION SUCCESSFUL" in raw,"Zephyr completion missing")
    require(set(host_records)==set(SCENARIOS),"host scenario inventory")
    for s in SCENARIOS:
        require(frames[s]==host_records[s]["frames"],"Renode/host mismatch: "+s)
    return frames

def compare_seeded(raw,host_records):
    require("PROJECT EXECUTION SUCCESSFUL" in raw,"Zephyr completion missing")
    frames=parse_seeded(raw)
    require(set(frames)==set(host_records),"seeded host scenario inventory")
    for key,observations in frames.items():
        require(observations==host_records[key]["frames"],"Renode/host seeded mismatch")
    return {f"{seed}-{scenario}":observations for (seed,scenario),observations in frames.items()}

def replay(executable,elf,host,zephyr_commit,manifest,output,seeded=False):
    executable,elf,host,manifest,output=map(lambda p:Path(p).resolve(),
                                           (executable,elf,host,manifest,output))
    require(re.fullmatch(r"[a-f0-9]{40}",zephyr_commit) is not None,"Zephyr commit")
    require(not output.exists() and elf.is_file() and manifest.is_file(),"input/output scope")
    require(0<elf.stat().st_size<=32*1024*1024 and 0<manifest.stat().st_size<=1024*1024,"input size")
    version=subprocess.run([str(executable),"--version"],capture_output=True,text=True,timeout=10,check=True)
    identity=(version.stdout+version.stderr).strip()
    require(re.search(r"(?<![A-Za-z0-9])v?1\.16\.0(?:\.[0-9]+)?(?=\s|$)",identity) is not None,"Renode version mismatch: "+repr(identity[:1000]))
    elf_hash=digest(elf); manifest_hash=digest(manifest); host_hash=digest(host)
    with tempfile.TemporaryDirectory(prefix="zarc-renode-") as directory:
        root=Path(directory)
        require(re.fullmatch(r"[/A-Za-z0-9_.-]+",str(root)) is not None,"unsupported script path")
        shutil.copyfile(elf,root/"reference.elf")
        script=root/"reference.resc"
        uart=root/"uart.log"
        script.write_text(
            'mach create "zarc-reference"\n'
            'machine LoadPlatformDescription @platforms/boards/stm32f4_discovery-kit.repl\n'
            f'sysbus LoadELF @{root}/reference.elf\n'
            f'sysbus.usart2 CreateFileBackend @{uart}\n'
            'emulation RunFor "2.0"\n'
            'quit\n',encoding="utf-8")
        with (root/"monitor.log").open("wb") as stream:
            subprocess.run([str(executable),"--disable-xwt","--plain","--console","--execute",f"include @{script}"],
                           cwd=root,stdin=subprocess.DEVNULL,stdout=stream,stderr=subprocess.STDOUT,
                           timeout=120,check=True)
        require(uart.is_file() and 0<uart.stat().st_size<=65536,"missing or oversized UART log; monitor tail: "+(root/"monitor.log").read_text(encoding="utf-8",errors="replace")[-2000:])
        raw=uart.read_text(encoding="utf-8")
        require(digest(elf)==elf_hash and digest(root/"reference.elf")==elf_hash and
                digest(manifest)==manifest_hash and digest(host)==host_hash,"input identity changed")
        if seeded:
            from seeded_native import SEEDS
            hosts={(seed,s):run_seeded(host,seed,s) for seed in SEEDS for s in SCENARIOS}
            frames=compare_seeded(raw,hosts)
        else:
            hosts={s:run(host,s) for s in SCENARIOS}
            frames=compare(raw,hosts)
        require(digest(host)==host_hash,"host binary changed")
        revisions={record["source_commit"] for record in hosts.values()}
        require(len(revisions)==1,"mixed source revision")
        report={"schema":1,"provider":"upstream-renode","version_output":identity,
                "board":BOARD,"source_commit":revisions.pop(),
                "zephyr_commit":zephyr_commit,"manifest_sha256":manifest_hash,
                "elf_sha256":elf_hash,"uart_sha256":digest(uart),"frames":frames,
                "qualification_asserted":False,
                "limitations":"Logical stimulus and UART comparison only; no physical timing or peripheral fidelity."}
        if seeded:
            report.update(profile="seeded-lcg32-v1",host_binary_sha256=host_hash,
                          limitations="Three fixed seeds and four synthetic logical scenarios; no physical timing or peripheral fidelity.")
        output.mkdir()
        (output/"comparison.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
        for p in (script,uart,root/"monitor.log"):
            shutil.copyfile(p,output/p.name)
        shutil.copyfile(manifest,output/"zephyr-frozen.yml")
        return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("renode","elf","host"):p.add_argument(name,type=Path)
    p.add_argument("zephyr_commit")
    for name in ("manifest","output"):p.add_argument(name,type=Path)
    p.add_argument("--seeded",action="store_true",help="Run the fixed seeded fixture")
    a=p.parse_args()
    replay(a.renode,a.elf,a.host,a.zephyr_commit,a.manifest,a.output,seeded=a.seeded)
if __name__=="__main__":main()
