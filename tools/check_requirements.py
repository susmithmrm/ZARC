"""Check register structure; never infer verification from a file mapping."""
import csv
import io
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
FIELDS = {"id", "area", "statement", "applicability", "verification", "state", "candidate"}
STATES = {"proposed", "implemented", "verified", "admitted"}
Z12_TAG = "requirements-v1.0.0"
Z12_COMMIT = "f0ba658a7eab25bd46f705deddf9e4dcb538dbbd"
Z12_PATH = "docs/architecture/12-Requirements-Verification.csv"


def frozen_ids():
    def git(*args):
        return subprocess.check_output(
            ["git", *args], cwd=ROOT, encoding="utf-8-sig", stderr=subprocess.PIPE
        )

    try:
        commit = git("rev-parse", "--verify", f"refs/tags/{Z12_TAG}^{{commit}}").strip()
        if commit != Z12_COMMIT:
            raise ValueError(f"{Z12_TAG}: unexpected frozen baseline commit {commit}")
        source = git("show", f"{Z12_COMMIT}:{Z12_PATH}")
    except subprocess.CalledProcessError as error:
        raise ValueError(f"cannot read frozen Z12 from {Z12_TAG}: {error.stderr.strip()}") from error
    ids = {row["ID"] for row in csv.DictReader(io.StringIO(source))}
    if not ids:
        raise ValueError("frozen Z12 contains no requirements")
    return ids

def main():
    data = json.loads((ROOT / "requirements/system.json").read_text(encoding="utf-8"))
    reserved_ids = frozen_ids()
    seen = set()
    for row in data:
        if set(row) != FIELDS:
            raise ValueError(f"invalid fields: {row}")
        key = row["id"]
        if key in reserved_ids:
            raise ValueError(f"{key}: identifier is reserved by frozen Z12")
        if not re.fullmatch(r"(?:ZARC|DRAFT)-[A-Z]+-[0-9]{3}", key) or key in seen:
            raise ValueError(f"invalid or duplicate identifier: {key}")
        seen.add(key)
        for field in ("area", "statement", "applicability", "verification"):
            if not isinstance(row[field], str) or not row[field].strip():
                raise ValueError(f"{key}: missing {field}")
        if " shall " not in row["statement"]:
            raise ValueError(f"{key}: missing normative statement")
        if row["state"] not in STATES:
            raise ValueError(f"{key}: invalid state")
        if row["state"] != "proposed":
            raise ValueError(f"{key}: evidence and admission records not yet supported")
        if not isinstance(row["candidate"], list):
            raise ValueError(f"{key}: invalid candidate list")
        for item in row["candidate"]:
            path = (ROOT / item).resolve()
            if not path.is_relative_to(ROOT) or not path.is_file():
                raise ValueError(f"{key}: invalid candidate path {item}")
    if not seen:
        raise ValueError("empty register")
    print(f"{len(seen)} proposed requirements; structure checked, no acceptance inferred")
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
