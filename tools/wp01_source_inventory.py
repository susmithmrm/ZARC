# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Inventory tracked engineering files for review; no behavior verdict."""
import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROOTS = {"src", "include", "host", "platform", "interfaces", "apps", "tools", "tests", "config"}


def inventory(root):
    root = root.resolve()
    catalog = json.loads((root / "docs/realization/component-catalog.json").read_text(encoding="utf-8"))
    baseline = json.loads((root / "docs/realization/LOGICAL-BASELINE.json").read_text(encoding="utf-8"))
    commit = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    raw = subprocess.check_output(["git", "-C", str(root), "ls-tree", "-rz", "HEAD"])
    tracked = {}
    for record in raw.split(b"\0"):
        if not record:
            continue
        metadata, path = record.split(b"\t", 1)
        mode, kind, sha = metadata.decode("ascii").split(" ")
        path = path.decode("utf-8")
        if kind == "blob":
            tracked[path] = (mode, sha)
    refs = {}
    for c in catalog["components"]:
        for p in c["candidate_paths"]:
            if p not in tracked:
                raise ValueError("catalog refers to missing tracked path: " + p)
            refs.setdefault(p, []).append(c["id"])
    rows = []
    for path, (mode, sha) in sorted(tracked.items()):
        if path.split("/", 1)[0] not in ROOTS and path not in {
                "CMakeLists.txt", "CMakePresets.json", "west.yml"}:
            continue
        rows.append({"path": path, "mode": mode, "git_blob_sha": sha,
                     "candidate_catalog_links": sorted(refs.get(path, [])),
                     "behavior_review": "OPEN", "acceptance": "NOT ASSERTED"})
    return {"schema": 1, "commit": commit, "architecture_baseline": baseline["baseline"],
            "status": "PATH_INVENTORY_ONLY", "engineering_paths": len(rows),
            "candidate_linked_paths": sum(bool(r["candidate_catalog_links"]) for r in rows),
            "unlisted_paths": sum(not r["candidate_catalog_links"] for r in rows),
            "files": rows}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    report = inventory(ROOT)
    a.out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "files"}, sort_keys=True))


if __name__ == "__main__":
    main()
