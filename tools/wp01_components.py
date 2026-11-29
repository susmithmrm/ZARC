# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""I17 metadata experiment: validate benign package composition off target.
No native configuration, authorization, timing or product admission verdict.
"""
import argparse
import re
from pathlib import Path

from evidence_io import atomic_write, load
from wp01_graph import canonical, digest

IDENT = re.compile(r"[a-z][a-z0-9_]{0,63}")
VERSION = re.compile(r"(0|[1-9][0-9]{0,8})\.(0|[1-9][0-9]{0,8})\.(0|[1-9][0-9]{0,8})")
LIFECYCLE = ("initialize", "start", "quiesce", "stop")
LIMITS = ("ram_bytes", "flash_bytes", "queue_slots")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fields(value, expected, where):
    require(isinstance(value, dict) and set(value) == set(expected.split()), where + ": fields")


def ident(value, where):
    require(isinstance(value, str) and IDENT.fullmatch(value) is not None, where + ": identity")


def version(value, where):
    require(isinstance(value, str) and VERSION.fullmatch(value) is not None, where + ": version")


def positive(value, where, zero=False):
    require(type(value) is int and (0 if zero else 1) <= value <= 0xffffffff, where + ": allocation")


def text(value, where):
    require(isinstance(value, str) and 0 < len(value.strip()) <= 256, where + ": text")


def resource_limits(value, where):
    fields(value, " ".join(LIMITS), where)
    for key in LIMITS:
        positive(value[key], where + "." + key, zero=True)


def named(rows, where):
    require(isinstance(rows, list) and len(rows) <= 64, where + ": list")
    result = {}
    for row in rows:
        require(isinstance(row, dict), where + ": object")
        key = row.get("id")
        ident(key, where)
        require(key not in result, where + ": duplicate " + key)
        result[key] = row
    return result


def descriptor(d):
    fields(d, "schema id release interface_release maintainer license build_ref conformance_ref "
           "ports runnables resources lifecycle dependencies criticality failure state_schema", "descriptor")
    require(type(d["schema"]) is int and d["schema"] == 1, "descriptor schema")
    ident(d["id"], "component")
    for key in ("release", "interface_release", "state_schema"):
        version(d[key], key)
    for key in ("maintainer", "license", "build_ref", "conformance_ref"):
        text(d[key], key)
    require(d["criticality"] == "benign_fixture", "experiment restricted to benign fixture")
    require(d["failure"] == "unavailable", "failure disposition")
    require(d["lifecycle"] == list(LIFECYCLE), "fixture lifecycle")
    resource_limits(d["resources"], "resources")
    ports = named(d["ports"], "ports")
    for p in ports.values():
        fields(p, "id direction type unit version version_evolution interaction initial_validity delivery lifetime required", "port")
        require(p["direction"] in ("in", "out"), "port direction")
        require(p["type"] in ("uint16", "bool"), "fixture port type")
        version(p["version"], "port version")
        require(p["unit"] == {"uint16": "count", "bool": "boolean"}[p["type"]], "fixture port unit")
        require(p["version_evolution"] == "exact_only", "version evolution policy")
        require(p["interaction"] in ("sample", "event"), "fixture interaction")
        require(p["initial_validity"] == "unknown", "initial validity")
        require(p["delivery"] == {"sample": "latest", "event": "counted"}[p["interaction"]],
                "interaction/delivery mismatch")
        require(p["lifetime"] == "copied", "fixture lifetime")
        require(type(p["required"]) is bool and (p["direction"] == "in" or not p["required"]),
                "required input declaration")
    runnables = named(d["runnables"], "runnables")
    require(bool(runnables), "runnable allocation missing")
    for r in runnables.values():
        fields(r, "id trigger period_us deadline_us execution_us blocking_us jitter_us "
                  "stack_bytes priority miss", "runnable")
        require(r["trigger"] == "periodic", "unsupported fixture trigger")
        for key in ("period_us", "deadline_us", "execution_us", "stack_bytes"):
            positive(r[key], key)
        for key in ("blocking_us", "jitter_us", "priority"):
            positive(r[key], key, zero=True)
        require(r["priority"] <= 255 and r["deadline_us"] <= r["period_us"]
                and r["execution_us"] + r["blocking_us"] + r["jitter_us"] <= r["deadline_us"],
                "invalid declared timing")
        require(r["miss"] == "unavailable", "missing deadline disposition")
    require(sum(r["stack_bytes"] for r in runnables.values()) <= d["resources"]["ram_bytes"],
            "declared stack exceeds component RAM allocation")
    deps = named(d["dependencies"], "dependencies")
    for dep in deps.values():
        fields(dep, "id interface_release", "dependency")
        version(dep["interface_release"], "dependency version")
        require(dep["id"] != d["id"], "self dependency")
    return d


def compose(packages, allocation):
    require(isinstance(packages, list) and 0 < len(packages) <= 64, "package count")
    by_id = named([descriptor(d) for d in packages], "components")
    fields(allocation, "schema placement budgets bindings", "allocation")
    require(type(allocation["schema"]) is int and allocation["schema"] == 1, "allocation schema")
    require(allocation["placement"] == "host_fixture", "only host fixture placement supported")
    resource_limits(allocation["budgets"], "aggregate budget")
    for key in LIMITS:
        require(sum(d["resources"][key] for d in by_id.values()) <= allocation["budgets"][key],
                "aggregate budget exceeded: " + key)
    pending = {}
    for key, d in by_id.items():
        deps = {x["id"] for x in d["dependencies"]}
        for dep in d["dependencies"]:
            target = by_id.get(dep["id"])
            require(target is not None and target["interface_release"] == dep["interface_release"],
                    "missing/incompatible dependency: " + dep["id"])
        pending[key] = deps
    order = []
    while pending:
        ready = sorted(key for key, deps in pending.items() if deps <= set(order))
        require(bool(ready), "cyclic component dependencies")
        order.extend(ready)
        for key in ready:
            del pending[key]
    ports = {(d["id"], p["id"]): p for d in by_id.values() for p in d["ports"]}
    connected = set()
    edges = []
    bindings = allocation["bindings"]
    require(isinstance(bindings, list) and len(bindings) <= 4096, "binding count")
    for b in bindings:
        fields(b, "producer output consumer input", "binding")
        for key in b:
            ident(b[key], key)
        src, dst = (b["producer"], b["output"]), (b["consumer"], b["input"])
        require(src in ports and dst in ports, "unresolved port binding")
        out, inp = ports[src], ports[dst]
        require(out["direction"] == "out" and inp["direction"] == "in", "port direction mismatch")
        require(dst not in connected, "multiple producers for input")
        require(all(out[k] == inp[k] for k in
                    ("type", "unit", "version", "version_evolution", "interaction", "initial_validity", "delivery", "lifetime")),
                "incompatible typed port")
        connected.add(dst)
        edges.append(dict(b))
    required = {key for key, p in ports.items() if p["direction"] == "in" and p["required"]}
    require(required <= connected, "unbound required input")
    # Port data flow is not a startup prerequisite; actual runtime scheduling is open.
    ordered_packages = [by_id[key] for key in sorted(by_id)]
    return {"schema": 1, "status": "METADATA_COMPATIBLE_CANDIDATE_NOT_ADMITTED",
            "architecture_baseline": "architecture-v1.0.0",
            "component_fingerprints": {d["id"]: digest(canonical(d)) for d in ordered_packages},
            "startup_order": order, "bindings": sorted(edges, key=canonical),
            "declared_resource_totals": {k: sum(d["resources"][k] for d in ordered_packages) for k in LIMITS},
            "allocation_fingerprint": digest(canonical(allocation)),
            "unresolved": ["Actual source/package provenance and conformance", "Native placement and HSI",
                           "Actual timing, memory, isolation and lifecycle behavior", "Accountable approval"]}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("allocation", type=Path)
    p.add_argument("packages", nargs="+", type=Path)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    try:
        atomic_write(a.out, canonical(compose([load(x) for x in a.packages], load(a.allocation))))
    except (ValueError, TypeError, KeyError, OSError) as error:
        p.exit(1, "Rejected: " + str(error) + "\n")


if __name__ == "__main__":
    main()
