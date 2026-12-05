"""Run portable native logical fixture and independently check all six outputs."""
# SPDX-License-Identifier: MIT
import argparse
import os
import selectors
import subprocess
import time
from pathlib import Path

def run(binary, elf, out):
    expected=[f"ZARC-QEMU {v} {i} {b} {d if b else 0}" for v,d in enumerate((50,25)) for i,b in enumerate((0,1,0))]
    observed=[]
    deadline=time.monotonic()+30
    with out.open("wb") as log, subprocess.Popen(
        [str(binary),"-cpu","cortex-m3","-machine","lm3s6965evb","-nographic","-vga","none","-monitor","none","-serial","stdio","-kernel",str(elf)],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT) as proc:
        try:
            with selectors.DefaultSelector() as selector:
                selector.register(proc.stdout,selectors.EVENT_READ)
                pending=b""
                while time.monotonic()<deadline:
                    if not selector.select(timeout=.25):
                        if proc.poll() is not None: break
                        continue
                    data=os.read(proc.stdout.fileno(),4096)
                    if not data: break
                    log.write(data)
                    pending+=data
                    if len(pending)>65536: raise ValueError("unbounded UART line")
                    while b"\n" in pending:
                        raw,pending=pending.split(b"\n",1)
                        line=raw.decode("utf-8","replace").strip()
                        if line.startswith("ZARC-QEMU FAIL"): raise ValueError(line)
                        if line.startswith("ZARC-QEMU STACK"): continue
                        if line=="ZARC-QEMU DONE":
                            if observed!=expected: raise ValueError("logical oracle mismatch")
                            return
                        if line.startswith("ZARC-QEMU "): observed.append(line)
            raise ValueError("native QEMU completion marker missing")
        finally:
            proc.terminate()
            try: proc.wait(timeout=3)
            except subprocess.TimeoutExpired: proc.kill()

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("binary",type=Path)
    p.add_argument("elf",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    run(a.binary,a.elf,a.out)
