# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Independent GraphML roundtrip using NetworkX; intentionally never imports the converter."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import subprocess

PROFILE = "ZARC-TRACE-GRAPHML-V1"
SELECTED = ("ZARC-SUP-014", "ZARC-SYS-001", "ZARC-VER-010")


def save(path, data):
    with path.open("x", encoding="utf-8") as file:
        json.dump(data, file, indent=2, sort_keys=True)
        file.write("\n")


def table(path, key):
    with path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    results = {r[key]: r for r in rows}
    if not results or len(results) != len(rows):
        raise SystemExit("not a unique trace source inventory")
    return results


def fixture(root, output):
    revision = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    canonical = table(root / "docs/requirements-v2/Z12.csv", "ID")
    ledger = table(root / "requirements/CURRENT-IMPLEMENTATION.csv", "Requirement_ID")
    nodes = []
    edges = []

    def node(key, kind, verdict, digest="NONE"):
        nodes.append({"id": key, "kind": kind, "version": revision, "verdict": verdict,
                      "content_sha256": digest})

    def link(key, source, target, relation):
        edges.append({"id": key, "source": source, "target": target, "relation": relation})

    config = "CFG-CANDIDATE-TRACE"
    node(config, "CONFIGURATION", "DECLARED")
    for i, rid in enumerate(SELECTED, 1):
        row = ledger[rid]
        tid = canonical[rid]["Verification_ID"]
        if row["Verification_ID"] != tid or row["Evidence"] != "NOT RUN":
            raise SystemExit("fixture expects exact candidate NOT RUN trace")
        raw = json.dumps(row, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
        evidence = f"EVID-LEDGER-ROW-{i}"
        node(rid, "REQUIREMENT", "NOT_RUN")
        node(tid, "TEST", "NOT_RUN")
        # A recorded trace-row digest is not a recorded successful test result.
        node(evidence, "EVIDENCE", "RECORDED", hashlib.sha256(raw).hexdigest())
        link(f"TRACE-VERIFIES-{i}", tid, rid, "VERIFIES")
        link(f"TRACE-SCOPED-{i}", tid, config, "SCOPED_TO")
        link(f"TRACE-RECORDS-{i}", evidence, tid, "RECORDS")
    save(output, {"profile": PROFILE, "source_commit": revision, "nodes": sorted(nodes, key=lambda x: x["id"]),
                  "edges": sorted(edges, key=lambda x: x["id"])})


def snapshot(graph):
    if not graph.is_directed():
        raise SystemExit("not an independent directed graph")
    return {"profile": graph.graph["profile"], "source_commit": graph.graph["source_commit"],
            "nodes": sorted([{"id": key, **data} for key, data in graph.nodes(data=True)], key=lambda x: x["id"]),
            "edges": sorted([{"source": src, "target": dst, "id": key, **data}
                             for src, dst, key, data in graph.edges(keys=True, data=True)], key=lambda x: x["id"])}


def exchange(expected_file, first, second):
    import networkx as nx

    if nx.__version__ != "3.4.2":
        raise SystemExit("independent implementation version not pinned")
    expected = json.loads(expected_file.read_bytes())
    graph = nx.read_graphml(first, node_type=str, edge_key_type=str, force_multigraph=True)
    if snapshot(graph) != expected:
        raise SystemExit("NetworkX independently reconstructed different IDs, verdicts or link types")
    extra_node = "CFG-CANDIDATE-TRACE"
    graph.nodes[extra_node]["reviewer_note"] = "Example optional field, outside the selected profile"
    # NetworkX edges use the original GraphML ID as the MultiDiGraph key.
    nx.write_graphml(graph, second, encoding="utf-8")
    rerendered = nx.read_graphml(second, node_type=str, edge_key_type=str, force_multigraph=True)
    if rerendered.nodes[extra_node].pop("reviewer_note", None) is None or snapshot(rerendered) != expected:
        raise SystemExit("NetworkX re-export did not preserve the agreed semantics")


def verify(expected_file, report_file, summary):
    expected = json.loads(expected_file.read_bytes())
    imported = json.loads(report_file.read_bytes())
    if imported != {"graph": expected, "approval_inferred": False,
                    "unsupported_fields": [{"scope": "node", "field": "reviewer_note", "type": "string",
                                             "locations": ["CFG-CANDIDATE-TRACE"]}]}:
        raise SystemExit("semantic drift or unsupported field was not explicitly reported")
    save(summary, {"implementation": "NetworkX", "implementation_version": "3.4.2",
                   "source_commit": expected["source_commit"], "nodes": len(expected["nodes"]),
                   "links": len(expected["edges"]), "statuses_preserved": True,
                   "unsupported_fields": imported["unsupported_fields"], "approval_inferred": False})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("fixture", "exchange", "verify"))
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args()
    {"fixture": fixture, "exchange": exchange, "verify": verify}[args.step](*args.paths)


if __name__ == "__main__":
    main()
