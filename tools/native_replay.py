"""Compare actual Zephyr native_sim logical records with the same host fixtures."""
import argparse
import json
from pathlib import Path
import subprocess
from lab_recording import (SCENARIOS, NATIVE_PROVIDER, NATIVE_LIMITATIONS,
                           digest, loads, require, save, validate)
from reference_lab import run, verify_oracle, ROOT

def parse_output(output):
    require(len(output.encode("utf-8")) <= 65536, "native output limit")
    records = {scenario: [] for scenario in SCENARIOS}
    complete = False
    for line in output.splitlines():
        if line == "ZARC_REPLAY_COMPLETE":
            require(not complete, "duplicate completion")
            complete = True
        elif line.startswith("ZARC_FRAME "):
            require(not complete, "frame after completion")
            _, scenario, payload = line.split(" ", 2)
            require(scenario in records, "unknown native scenario")
            records[scenario].append(loads(payload))
            require(len(records[scenario]) <= 5, "extra native frame")
    require(complete, "missing native replay completion")
    for scenario, frames in records.items():
        verify_oracle(frames,scenario)
    return records

def run_native(binary, host, zephyr_commit, manifest, output):
    binary=Path(binary).resolve()
    manifest=Path(manifest)
    output=Path(output)
    require(not output.exists(), "new output directory required")
    before=digest(binary)
    manifest_digest=digest(manifest)
    completed=subprocess.run([str(binary)],capture_output=True,text=True,timeout=30,check=True)
    require(digest(binary)==before and digest(manifest)==manifest_digest, "native inputs changed")
    observations=parse_output(completed.stdout)
    host_records={scenario:run(host,scenario) for scenario in SCENARIOS}
    native={}
    for scenario in SCENARIOS:
        reference=host_records[scenario]
        require(reference["frames"]==observations[scenario], "host/native mismatch: "+scenario)
        native[scenario]=validate({
            **reference,"schema":2,"provider":NATIVE_PROVIDER,
            "binary_sha256":before,"limitations":NATIVE_LIMITATIONS,
            "frames":observations[scenario],"provider_details":{
                "zephyr_commit":zephyr_commit,"manifest_sha256":manifest_digest,
                "board":"native_sim/native/64"
            }
        })
    output.mkdir()
    (output/"native-stdout.txt").write_text(completed.stdout,encoding="utf-8")
    (output/"native-stderr.txt").write_text(completed.stderr,encoding="utf-8")
    (output/"zephyr-manifest.yml").write_bytes(manifest.read_bytes())
    for scenario, record in native.items():
        save(record,output/(scenario+".json"))
        save(host_records[scenario],output/(scenario+"-host.json"))
    summary={"provider":NATIVE_PROVIDER,"scenarios":list(SCENARIOS),
             "comparison":"exact logical frame match","qualification_asserted":False,
             "source_commit":host_records["nominal"]["source_commit"],
             "native_binary_sha256":before,"zephyr_commit":zephyr_commit,
             "manifest_sha256":manifest_digest}
    (output/"comparison.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,sort_keys=True))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("native_binary",type=Path)
    parser.add_argument("host_binary",type=Path)
    parser.add_argument("zephyr_commit")
    parser.add_argument("frozen_manifest",type=Path)
    parser.add_argument("output",type=Path)
    a=parser.parse_args()
    run_native(a.native_binary,a.host_binary,a.zephyr_commit,a.frozen_manifest,a.output)

if __name__=="__main__":
    main()
