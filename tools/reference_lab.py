"""Execute the current native host reference and record actual C output."""
import argparse
from pathlib import Path
import subprocess
import sys
from lab_recording import (SCHEMA, SCENARIOS, PROVIDER, LIMITATIONS, digest,
                           loads, require, save, validate)

ROOT = Path(__file__).resolve().parents[1]
# Fixed independent oracle, not a second implementation of thermal logic.
EXPECTED = {
    "nominal": ([0, 0, 1000, 1000, 0], [0, 0, 0, 0, 0]),
    "stale": ([0, 0, 1000, 1000, 1000], [0, 0, 0, 7, 7]),
    "invalid": ([0, 0, 1000, 1000, 1000], [0, 0, 0, 3, 3]),
    "duplicate": ([0, 0, 1000, 1000, 1000], [0, 0, 0, 8, 8]),
}

def verify_oracle(frames, scenario):
    from lab_recording import validate_frames
    require(scenario in SCENARIOS, "unknown scenario")
    validate_frames(frames)
    demand, faults = EXPECTED[scenario]
    require([f["simulated_demand_permille"] for f in frames] == demand and
            [f["fault"] for f in frames] == faults, "reference oracle mismatch")
    # Verify inputs independently of the outputs.
    require([f["temperature_mc"] for f in frames] == [20000,35000,45000,35000,25000],
            "stimulus mismatch")
    require([f["now_ms"] for f in frames] == [0,10,20,30,40], "logical-time mismatch")
    require([f["sequence"] for f in frames] == ([0,1,2,2,4] if scenario == "duplicate" else [0,1,2,3,4]),
            "sequence stimulus mismatch")
    require([f["measured_ms"] for f in frames] == ([0,10,20,9,40] if scenario == "stale" else [0,10,20,30,40]),
            "timestamp stimulus mismatch")
    require([f["input_quality"] for f in frames] == ([1,1,1,0,1] if scenario == "invalid" else [1]*5),
            "quality stimulus mismatch")


def run(binary, scenario):
    require(scenario in SCENARIOS, "unknown scenario")
    binary = Path(binary).resolve()
    # Caller supplies a trusted locally built reference executable only.
    before = digest(binary)
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"],
                                       cwd=ROOT, text=True).strip()
    require(not subprocess.check_output(
        ["git", "status", "--porcelain", "--untracked-files=no"],
        cwd=ROOT, text=True).strip(), "tracked source modifications; use clean checkout")
    completed = subprocess.run([str(binary), scenario], capture_output=True,
                               text=True, timeout=5, check=True)
    require(digest(binary) == before, "binary changed during experiment")
    require(len(completed.stdout) <= 16384, "unexpected reference output size")
    frames = [loads(line) for line in completed.stdout.splitlines()]
    result = validate({
        "schema": SCHEMA, "provider": PROVIDER, "scenario": scenario,
        "binary_sha256": before, "source_commit": revision,
        "controller": "thermal-reference", "clock": "logical-ms",
        "limitations": LIMITATIONS, "frames": frames, "qualification_asserted": False
    })
    verify_oracle(frames,scenario)
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("scenario", choices=SCENARIOS)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        save(run(args.binary,args.scenario),args.output)
    except (OSError,ValueError,subprocess.SubprocessError) as error:
        parser.exit(1, str(error)+"\n")

if __name__ == "__main__":
    main()
