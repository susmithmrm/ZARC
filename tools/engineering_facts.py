"""Merge benign engineering fact revisions; never approve an unresolved change."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from lab_recording import loads, require

TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}")
MAX_FACTS = 1024
MAX_BYTES = 1024 * 1024

def token(value):
    return isinstance(value, str) and TOKEN.fullmatch(value) is not None

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("utf-8")

def identity(value):
    return hashlib.sha256(canonical(value)).hexdigest()

def validate_fact(fact):
    require(type(fact) is dict and set(fact) == {"key", "value", "unit", "source", "revision", "owner"},
            "fact fields")
    require(all(token(fact[k]) for k in ("key", "unit", "source", "revision", "owner")),
            "fact identity")
    value = fact["value"]
    require(type(value) in (str, int, bool) and
            (type(value) is not str or len(value) <= 256) and
            (type(value) is not int or -2**63 <= value < 2**63), "fact value")
    return fact

def index(facts):
    require(type(facts) is list and len(facts) <= MAX_FACTS, "fact inventory")
    result = {}
    for fact in facts:
        validate_fact(fact)
        require(fact["key"] not in result, "duplicate fact")
        result[fact["key"]] = fact
    return result

def resolve(base, changes):
    """Propose a new inventory from edits against one exact base.

    Equal values from different sources retain all provenance. Conflicting
    values/units never produce a resolved inventory. Deletion is unsupported.
    """
    originals = index(base)
    normalized = [originals[k] for k in sorted(originals)]
    before = identity(normalized)
    require(type(changes) is list and 0 < len(changes) <= 32, "change inventory")
    proposals, seen = {}, set()
    for change in changes:
        require(type(change) is dict and set(change) == {"id", "base_sha256", "facts"}, "change fields")
        require(token(change["id"]) and change["id"] not in seen, "change identity")
        require(change["base_sha256"] == before, "change base mismatch")
        seen.add(change["id"])
        for key, fact in index(change["facts"]).items():
            proposals.setdefault(key, []).append({"change": change["id"], "fact": fact})
    conflicts = []
    resolved = []
    for key in sorted(set(originals) | set(proposals)):
        offered = sorted(proposals.get(key, []), key=lambda r: r["change"])
        if not offered:
            resolved.append({"key": key, "value": originals[key]["value"],
                             "unit": originals[key]["unit"], "provenance": [originals[key]]})
            continue
        unique = {canonical([r["fact"]["value"], r["fact"]["unit"]]) for r in offered}
        if len(unique) != 1:
            conflicts.append({"key": key, "base": originals.get(key), "proposals": offered})
            continue
        value = offered[0]["fact"]
        resolved.append({"key": key, "value": value["value"], "unit": value["unit"],
                         "provenance": [r["fact"] for r in offered]})
    require(len(resolved) + len(conflicts) <= MAX_FACTS, "resolved inventory limit")
    return {"schema": 1, "before_sha256": before, "change_ids": sorted(seen),
            "base_facts": normalized, "submitted_changes": sorted(changes,key=lambda c:c["id"]),
            "conflicts": conflicts, "after_sha256": None if conflicts else identity(resolved),
            "proposed_facts": None if conflicts else resolved, "admission": "none",
            "review": "OPEN"}

def read(path):
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    require(0 < len(raw) <= MAX_BYTES, "input size")
    return loads(raw.decode("utf-8"))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("changes", type=Path)
    args = parser.parse_args()
    result = resolve(read(args.base), read(args.changes))
    print(json.dumps(result, indent=2, sort_keys=True))
    return 2 if result["conflicts"] else 0

if __name__ == "__main__":
    raise SystemExit(main())
