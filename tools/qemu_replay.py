"""Compare actual upstream QEMU/Twister logs to the common host reference.

The caller supplies a trusted CI output directory from a single successful
Twister run. No physical timing, peripheral fidelity or qualification claim.
"""
import argparse
import json
from pathlib import Path
import re
from lab_recording import SCENARIOS, digest, require
from native_replay import parse_output
from reference_lab import run

BOARD = "qemu_cortex_m3"
BOARD_IDENTITIES = (BOARD, "qemu_cortex_m3/ti_lm3s6965")
TEST = "zarc.reference.replay"

def select_run(report):
    require(type(report) is dict and type(report.get("testsuites")) is list, "Twister report schema")
    suites = [r for r in report["testsuites"] if r.get("name") == TEST]
    require(len(suites) == 1, "expected exactly one reference suite")
    suite = suites[0]
    require(suite.get("platform") in BOARD_IDENTITIES and suite.get("status") == "passed",
            "expected executed passing QEMU reference suite: "+repr((suite.get("platform"),suite.get("status"))))
    cases = suite.get("testcases")
    require(type(cases) is list and cases and all(c.get("status") == "passed" for c in cases),
            "missing or failed executed test cases")
    return suite

def read_log(path):
    with path.open("rb") as stream:
        raw = stream.read(65537)
    require(0 < len(raw) <= 65536, "QEMU log size")
    return raw.decode("utf-8")

def compare_log(raw, host_records):
    frames = parse_output(raw)
    require("PROJECT EXECUTION SUCCESSFUL" in raw, "missing successful project marker")
    require(set(host_records) == set(SCENARIOS), "host scenario inventory")
    for scenario in SCENARIOS:
        require(frames[scenario] == host_records[scenario]["frames"], "host/QEMU mismatch: "+scenario)
    return frames

def compare_directory(twister_dir, host, zephyr_commit, manifest, output):
    twister_dir, manifest, output = map(Path,(twister_dir,manifest,output))
    require(re.fullmatch(r"[0-9a-f]{40}",zephyr_commit) is not None, "Zephyr revision")
    require(not output.exists(), "new output directory required")
    report_path=twister_dir/"twister.json"
    with report_path.open(encoding="utf-8") as stream:
        suite=select_run(json.load(stream))
    logs=list(twister_dir.rglob("handler.log"))
    require(len(logs)==1, "ambiguous or missing QEMU execution log")
    log=logs[0]
    images=list(log.parent.rglob("zephyr.elf"))
    require(len(images)==1, "ambiguous or missing QEMU ELF")
    elf=images[0]
    raw=read_log(log)
    host_records={scenario:run(host,scenario) for scenario in SCENARIOS}
    frames=compare_log(raw,host_records)
    result={"schema":1,"provider":"upstream-qemu-zephyr","board":suite["platform"],
            "source_commit":host_records["nominal"]["source_commit"],
            "zephyr_commit":zephyr_commit,"manifest_sha256":digest(manifest),
            "elf_sha256":digest(elf),"raw_log_sha256":digest(log),
            "twister_report_sha256":digest(report_path),"suite":suite["name"],
            "scenarios":frames,"comparison":"exact logical frame match",
            "qualification_asserted":False,
            "limitations":"Emulated Cortex-M3 logical input execution; no physical plant, MCU timing or safety correlation."}
    output.mkdir()
    (output/"comparison.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    (output/"handler.log").write_bytes(log.read_bytes())
    (output/"twister.json").write_bytes(report_path.read_bytes())
    (output/"zephyr-frozen.yml").write_bytes(manifest.read_bytes())
    print(json.dumps({k:v for k,v in result.items() if k!="scenarios"},sort_keys=True))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("twister_dir",type=Path)
    p.add_argument("host",type=Path)
    p.add_argument("zephyr_commit")
    p.add_argument("manifest",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    compare_directory(a.twister_dir,a.host,a.zephyr_commit,a.manifest,a.output)

if __name__=="__main__":
    main()
