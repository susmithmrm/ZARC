# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Bounded directed GraphML profile for local ZARC trace exchange."""
import argparse
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

NS = "http://graphml.graphdrawing.org/xmlns"
Q = "{" + NS + "}"
PROFILE = "ZARC-TRACE-GRAPHML-V1"
TOKEN = re.compile(r"[A-Za-z][A-Za-z0-9_.-]{0,95}")
VERSION = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,95}")
HEX40 = re.compile(r"[a-f0-9]{40}")
HEX64 = re.compile(r"[a-f0-9]{64}")
LIMIT = 1024 * 1024
ATTRS = {
    "graph": ("profile", "source_commit"),
    "node": ("kind", "version", "verdict", "content_sha256"),
    "edge": ("relation",),
}
VERDICTS = {
    "REQUIREMENT": {"NOT_RUN", "OPEN"},
    "CONFIGURATION": {"DECLARED", "UNASSESSED"},
    "TEST": {"NOT_RUN", "BLOCKED", "FAILED", "PASSED"},
    "EVIDENCE": {"RECORDED", "UNAVAILABLE"},
}
RELATIONS = {
    "VERIFIES": ("TEST", "REQUIREMENT"),
    "SCOPED_TO": ("TEST", "CONFIGURATION"),
    "RECORDS": ("EVIDENCE", "TEST"),
}


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def match(pattern, value):
    return type(value) is str and pattern.fullmatch(value) is not None


def fields(obj, *keys):
    return type(obj) is dict and obj.keys() == set(keys)


def unique_pairs(items):
    result = {}
    for key, value in items:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def normalized(data):
    need(fields(data, "profile", "source_commit", "nodes", "edges") and data["profile"] == PROFILE
         and match(HEX40, data["source_commit"]), "header or revision")
    nodes, edges = data["nodes"], data["edges"]
    need(type(nodes) is list and 0 < len(nodes) <= 1024 and type(edges) is list and len(edges) <= 4096,
         "graph size")
    by_node = {}
    for node in nodes:
        need(fields(node, "id", *ATTRS["node"]), "node fields")
        key, kind, version, verdict, digest = (node[k] for k in ("id", *ATTRS["node"]))
        need(match(TOKEN, key) and key not in by_node and match(VERSION, version) and type(kind) is str
             and kind in VERDICTS and type(verdict) is str and verdict in VERDICTS[kind], "node identity or verdict")
        require_digest = kind == "EVIDENCE" and verdict == "RECORDED"
        need(match(HEX64, digest) if require_digest else digest == "NONE", "content digest scope")
        by_node[key] = kind
    by_edge = set()
    for edge in edges:
        need(fields(edge, "id", "source", "target", *ATTRS["edge"]), "link fields")
        key, src, dst, rel = (edge[k] for k in ("id", "source", "target", "relation"))
        need(all(match(TOKEN, v) for v in (key, src, dst)) and key not in by_node and key not in by_edge
             and src in by_node and dst in by_node and type(rel) is str
             and RELATIONS.get(rel) == (by_node[src], by_node[dst]), "link identity or semantic type")
        by_edge.add(key)
    return {**data, "nodes": sorted(nodes, key=lambda x: x["id"]), "edges": sorted(edges, key=lambda x: x["id"])}


def to_graphml(data):
    data = normalized(data)
    ET.register_namespace("", NS)
    root = ET.Element(Q + "graphml")
    for scope, names in ATTRS.items():
        for name in names:
            ET.SubElement(root, Q + "key", {"id": scope + "_" + name, "for": scope,
                                            "attr.name": name, "attr.type": "string"})

    def add_values(element, scope, values):
        for key in ATTRS[scope]:
            ET.SubElement(element, Q + "data", {"key": scope + "_" + key}).text = values[key]

    graph = ET.SubElement(root, Q + "graph", {"id": "zarc", "edgedefault": "directed"})
    add_values(graph, "graph", data)
    for node in data["nodes"]:
        add_values(ET.SubElement(graph, Q + "node", {"id": node["id"]}), "node", node)
    for edge in data["edges"]:
        add_values(ET.SubElement(graph, Q + "edge", {k: edge[k] for k in ("id", "source", "target")}),
                   "edge", edge)
    ET.indent(root, space="  ")
    payload = ET.tostring(root, encoding="utf-8", xml_declaration=True) + b"\n"
    need(len(payload) <= LIMIT, "GraphML export size")
    return payload


def from_graphml(raw):
    # This profile is UTF-8 only. Refuse declarations/DTD/entities before parsing.
    need(type(raw) is bytes and 0 < len(raw) <= LIMIT, "GraphML input size")
    string = raw.decode("utf-8")
    need("<!" not in string and "\0" not in string, "markup declaration unsupported")
    root = ET.fromstring(string)
    need(root.tag == Q + "graphml" and all(c.tag in (Q + "key", Q + "graph") for c in root),
         "GraphML root profile")
    graphs = root.findall(Q + "graph")
    need(len(graphs) == 1, "one graph required")
    graph = graphs[0]
    need(graph.get("edgedefault") == "directed" and set(graph.attrib) <= {"id", "edgedefault"}
         and all(c.tag in (Q + "data", Q + "node", Q + "edge") for c in graph), "directed graph profile")

    keys = {}
    declared = set()
    unsupported = {}
    for key in root.findall(Q + "key"):
        need(set(key.attrib) == {"id", "for", "attr.name", "attr.type"} and not list(key),
             "unsupported key declaration or default")
        key_id, scope, name, dtype = (key.get(k) for k in ("id", "for", "attr.name", "attr.type"))
        need(match(TOKEN, key_id) and scope in ATTRS and match(TOKEN, name)
             and key_id not in keys and (scope, name) not in declared, "invalid or repeated GraphML key")
        declared.add((scope, name))
        if name in ATTRS[scope]:
            need(dtype == "string", "profile fields require string type")
        else:
            need(dtype in ("boolean", "int", "long", "float", "double", "string"), "unsupported key type")
            unsupported[scope, name] = {"scope": scope, "field": name, "type": dtype, "locations": []}
        keys[key_id] = (scope, name)

    def read_values(element, scope, identity):
        result = {}
        visited = set()
        for value in element.findall(Q + "data"):
            key = value.get("key")
            need(set(value.attrib) == {"key"} and key in keys and key not in visited
                 and not list(value) and keys[key][0] == scope, "data key, scope or duplication")
            visited.add(key)
            _, name = keys[key]
            if (scope, name) in unsupported:
                unsupported[scope, name]["locations"].append(identity)
            else:
                result[name] = value.text or ""
        need(result.keys() == set(ATTRS[scope]), "missing required GraphML data")
        return result

    data = read_values(graph, "graph", "graph")
    for tag in ("node", "edge"):
        rows = []
        expected = {"id"} if tag == "node" else {"id", "source", "target"}
        for item in graph.findall(Q + tag):
            need(item.attrib.keys() == expected and all(child.tag == Q + "data" for child in item),
                 "unsupported nested graph or link attributes")
            rows.append({**item.attrib, **read_values(item, tag, item.get("id"))})
        data[tag + "s"] = rows
    return {"graph": normalized(data),
            "unsupported_fields": [{**e, "locations": sorted(e["locations"])}
                                   for _, e in sorted(unsupported.items())],
            "approval_inferred": False}


def bounded(path):
    with path.open("rb") as stream:
        raw = stream.read(LIMIT + 1)
    need(0 < len(raw) <= LIMIT, "file size")
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("export", "import"))
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        raw = bounded(args.source)
        if args.mode == "export":
            payload = to_graphml(json.loads(raw.decode("utf-8"), object_pairs_hook=unique_pairs))
        else:
            payload = (json.dumps(from_graphml(raw), indent=2, sort_keys=True) + "\n").encode()
        with args.output.open("xb") as stream:
            stream.write(payload)
    except (OSError, ValueError, ET.ParseError) as err:
        parser.exit(2, f"exchange refused: {err}\n")


if __name__ == "__main__":
    main()
