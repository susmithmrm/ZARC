"""Record file digests and experiment metadata; not an assurance decision."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--configuration", required=True)
    parser.add_argument("--method", required=True)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("files", nargs="+", type=Path)
    args = parser.parse_args()
    revision = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    status = subprocess.check_output(
        ["git", "status", "--porcelain", "--untracked-files=normal"], cwd=ROOT, text=True)
    if status:
        parser.error("tracked or unignored working tree changes; use a clean checkout")
    output = args.out.resolve()
    records = []
    seen = set()
    for supplied in args.files:
        path = supplied.resolve()
        if path == output or path in seen or not path.is_file():
            parser.error(f"invalid or duplicate evidence input: {supplied}")
        seen.add(path)
        records.append({"path": str(supplied), "bytes": path.stat().st_size,
                        "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
    payload = {"schema": 1, "revision": revision, "configuration": args.configuration,
               "method": args.method, "files": records, "decision": "none"}
    with output.open("x", encoding="utf-8") as stream:
        json.dump(payload, stream, indent=2, sort_keys=True)
        stream.write("\n")

if __name__ == "__main__":
    main()
