# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""M03 closure inventory derived from one immutable commit, not a verdict."""
import argparse
from collections import Counter
import csv
import hashlib
import io
from pathlib import Path
import re
import subprocess

from evidence_io import atomic_write, dumps, loads
from swe2_native_evidence import git_output
from verify_evidence import BASELINE_FIELDS, TRACE_FIELDS

ROOT = Path(__file__).resolve().parents[1]
INPUTS = {
    "baseline": "docs/architecture/12-Requirements-Verification.csv",
    "trace": "docs/REQUIREMENT-TRACE.csv",
    "catalog": "docs/realization/component-catalog.json",
    "architecture": "docs/detailed-design/architecture-completion.json",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def csv_rows(raw, fields, label):
    reader = csv.reader(io.StringIO(raw.decode("utf-8"), newline=""), strict=True)
    require(tuple(next(reader, [])) == fields, label + ": unexpected header")
    rows = []
    for row in reader:
        require(len(row) == len(fields), label + ": invalid row width")
        rows.append(dict(zip(fields, row)))
    require(bool(rows), label + ": empty register")
    return rows


def indexed(rows, key, label):
    result = {}
    for row in rows:
        identity = row[key]
        require(isinstance(identity, str) and identity and identity.strip() == identity
                and identity not in result, label + ": blank or duplicate identity")
        result[identity] = row
    return result


def build(commit, snapshots, tracked):
    require(re.fullmatch(r"[0-9a-f]{40}", commit) is not None, "invalid commit")
    baseline = indexed(csv_rows(snapshots["baseline"], BASELINE_FIELDS, "baseline"),
                       "ID", "baseline")
    trace = indexed(csv_rows(snapshots["trace"], TRACE_FIELDS, "trace"),
                    "Requirement", "trace")
    require(set(trace) == set(baseline), "trace/baseline membership differs")
    catalog = loads(snapshots["catalog"])
    architecture = loads(snapshots["architecture"])
    components = indexed(catalog["components"], "id", "components")
    gates = indexed(architecture["admission_gates"], "id", "gates")
    deviations = indexed(architecture["open_deltas"], "id", "deviations")
    allocations = {}
    related = {cid: [] for cid in components}
    for cid, component in components.items():
        review = indexed(component["design_review"], "requirement", cid + " review")
        ids = component["requirements"]
        require(len(ids) == len(set(ids)) and set(ids) == set(review),
                cid + ": inconsistent allocation")
        for rid in ids:
            require(rid in baseline and rid not in allocations, "invalid primary allocation: " + rid)
            allocations[rid] = (cid, review[rid])
    require(set(allocations) == set(baseline), "incomplete primary allocation")
    for did, deviation in deviations.items():
        require(bool(deviation["components"]) and set(deviation["components"]) <= set(components),
                did + ": unknown component")
        require(bool(deviation["gates"]) and set(deviation["gates"]) <= set(gates),
                did + ": unknown admission gate")
        if deviation["status"] == "OPEN":
            for cid in deviation["components"]:
                related[cid].append(did)
    rows = []
    counts = Counter()
    by_component = {}
    by_owner = {}
    for rid, canonical in sorted(baseline.items()):
        row = trace[rid]
        require((row["Design"], row["Verification"], row["Method"], row["Acceptance"]) ==
                (canonical["Design_ref"], canonical["Verification_ID"],
                 canonical["Method"], canonical["Acceptance"]), rid + ": canonical mismatch")
        require(row["Status"] in {"OPEN", "PARTIAL_OPEN"} and row["Open_evidence"].strip(),
                rid + ": unsupported status or missing gap")
        cid, review = allocations[rid]
        require(review["verification_reference"]["id"] == canonical["Verification_ID"],
                rid + ": inconsistent verification allocation")
        code = list(filter(None, row["Candidate_code"].split(";")))
        tests = list(filter(None, row["Candidate_tests"].split(";")))
        require(all(p in tracked for p in code + tests), rid + ": unresolved candidate path")
        mapping = ("CANDIDATE_BOTH" if code and tests else
                   "CANDIDATE_PARTIAL" if code or tests else "UNMAPPED")
        owner = canonical["Owner"]
        require(bool(owner.strip()), rid + ": missing owner role")
        counts[mapping] += 1
        by_component.setdefault(cid, Counter())[mapping] += 1
        by_owner.setdefault(owner, Counter())[mapping] += 1
        delta_ids = sorted(related[cid])
        gate_ids = sorted({gate for did in delta_ids for gate in deviations[did]["gates"]})
        rows.append({
            "requirement": rid, "owner_role": owner, "primary_component": cid,
            "verification_id": canonical["Verification_ID"], "method": canonical["Method"],
            "release_gate": canonical["Gate"], "acceptance_criterion": canonical["Acceptance"],
            "scope_proposal": review["scope_proposal"],
            "portfolio_nonwaivable": review["portfolio_nonwaivable"],
            "applicability_expression": canonical["Profiles"],
            "candidate_code": code, "candidate_tests": tests, "mapping": mapping,
            "open_evidence": row["Open_evidence"], "trace_status": row["Status"],
            "canonical_verdict": canonical["Evidence"],
            "component_related_open_deviations": delta_ids,
            "component_related_admission_gates": gate_ids,
        })
    return {
        "schema": 1, "commit": commit, "status": "GAP_INVENTORY_NOT_ADMITTED",
        "input_sha256": {key: hashlib.sha256(raw).hexdigest()
                         for key, raw in sorted(snapshots.items())},
        "requirements": len(rows), "mapping_counts": dict(counts),
        "by_primary_component": {k: dict(v) for k, v in sorted(by_component.items())},
        "by_owner_role": {k: dict(v) for k, v in sorted(by_owner.items())},
        "admission_gates": [{"id": gid, "status": g["status"],
                             "responsible_role": g["responsible_role"],
                             "closure_evidence": g["closure_evidence"]}
                            for gid, g in sorted(gates.items())],
        "open_deviations": [{"id": did, "owner_role": d["owner_role"],
                             "components": d["components"], "gates": d["gates"],
                             "disposition": d["disposition"]}
                            for did, d in sorted(deviations.items()) if d["status"] == "OPEN"],
        "records": rows,
        "limitations": [
            "Candidate mappings are path inventory, not semantic coverage or execution results.",
            "Related deviations and gates are component-level review leads, not approved requirement dependencies.",
            "Owner roles are allocations, not named appointments or independent approvals.",
            "No applicability, hardware, acceptance, assessment or release verdict is changed.",
        ],
    }


def inventory(root, revision):
    commit = git_output(root, "rev-parse", "--verify", "--end-of-options",
                        revision + "^{commit}", text=True).strip()
    require(re.fullmatch(r"[0-9a-f]{40}", commit) is not None, "invalid commit")
    snapshots = {name: git_output(root, "cat-file", "blob", commit + ":" + path)
                 for name, path in INPUTS.items()}
    tracked = set()
    for entry in git_output(root, "ls-tree", "-rz", commit).split(b"\0"):
        if not entry:
            continue
        metadata, raw_path = entry.split(b"\t", 1)
        mode, kind, _ = metadata.split()
        if kind == b"blob" and mode in (b"100644", b"100755"):
            tracked.add(raw_path.decode("utf-8"))
    return build(commit, snapshots, tracked)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--revision", default="HEAD")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        report = inventory(args.root.resolve(), args.revision)
        atomic_write(args.out, dumps(report, sort_keys=True, indent=2) + "\n")
    except (OSError, ValueError, TypeError, KeyError, subprocess.CalledProcessError) as error:
        parser.exit(1, "Rejected: " + str(error) + "\n")
    print(dumps({"commit": report["commit"], "requirements": report["requirements"],
                 "mapping_counts": report["mapping_counts"], "status": report["status"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
