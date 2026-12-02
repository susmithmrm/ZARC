"""Check register structure; never infer verification from a file mapping."""
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
FIELDS = {"id", "area", "statement", "applicability", "verification", "state", "candidate"}
STATES = {"proposed", "implemented", "verified", "admitted"}

def main():
    data = json.loads((ROOT / "requirements/system.json").read_text(encoding="utf-8"))
    seen = set()
    for row in data:
        if set(row) != FIELDS:
            raise ValueError(f"invalid fields: {row}")
        key = row["id"]
        if not re.fullmatch(r"ZARC-[A-Z]+-[0-9]{3}", key) or key in seen:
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
