"""Validate a declarative, single-node function composition.

Budgets are declared estimates, not measured execution or schedulability evidence.
No code is loaded or executed by this tool.
"""
import argparse
import json
from pathlib import Path
import re
import sys

IDENTITY = re.compile(r"[a-z][a-z0-9_-]{0,63}")
VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")

class CompositionError(ValueError):
    pass

def require(condition, message):
    if not condition:
        raise CompositionError(message)

def fields(value, names, context):
    require(isinstance(value, dict) and set(value) == set(names.split()),
            f"{context}: unexpected or missing fields")

def identity(value, context):
    require(isinstance(value, str) and IDENTITY.fullmatch(value),
            f"{context}: invalid identity")
    return value

def version(value, context):
    require(isinstance(value, str) and VERSION.fullmatch(value),
            f"{context}: invalid version")
    return value

def integer(value, low, high, context):
    require(type(value) is int and low <= value <= high,
            f"{context}: integer outside [{low}, {high}]")
    return value

def array(value, context):
    require(isinstance(value, list), f"{context}: expected array")
    return value

def insert(mapping, key, value, context):
    require(key not in mapping, f"{context}: duplicate {key}")
    mapping[key] = value

def validate(data):
    fields(data, "schema node packages instances bindings", "composition")
    integer(data["schema"], 1, 1, "schema")
    node = data["node"]
    fields(node, "id placement memory_bytes cpu_permille resources", "node")
    identity(node["id"], "node")
    require(node["placement"] in ("distributed", "domain", "zone", "central", "island"),
            "node: invalid placement")
    memory_limit = integer(node["memory_bytes"], 1, 2**63-1, "node memory")
    cpu_limit = integer(node["cpu_permille"], 1, 1000, "node CPU")
    resources = {}
    for resource in array(node["resources"], "resources"):
        insert(resources, identity(resource, "resource"), None, "resources")

    packages = {}
    for package in array(data["packages"], "packages"):
        fields(package, "id version memory_bytes cpu_permille ports", "package")
        key = (identity(package["id"], "package"), version(package["version"], "package"))
        integer(package["memory_bytes"], 0, 2**63-1, "package memory")
        integer(package["cpu_permille"], 0, 1000, "package CPU")
        ports = {}
        for port in array(package["ports"], "ports"):
            fields(port, "id direction contract version required", "port")
            require(port["direction"] in ("input", "output"), "port: invalid direction")
            identity(port["contract"], "contract")
            version(port["version"], "contract")
            require(type(port["required"]) is bool, "port: required must be boolean")
            require(not port["required"] or port["direction"] == "input",
                    "port: only inputs may be required")
            insert(ports, identity(port["id"], "port"), port, "ports")
        insert(packages, key, (package, ports), "packages")

    instances = {}
    memory = cpu = 0
    for instance in array(data["instances"], "instances"):
        fields(instance, "id package version owns", "instance")
        name = identity(instance["id"], "instance")
        key = (identity(instance["package"], "instance package"),
               version(instance["version"], "instance package"))
        require(key in packages, f"{name}: package version unavailable")
        package, ports = packages[key]
        insert(instances, name, ports, "instances")
        memory += package["memory_bytes"]
        cpu += package["cpu_permille"]
        for resource in array(instance["owns"], "owned resources"):
            identity(resource, "owned resource")
            require(resource in resources, f"{name}: unknown resource {resource}")
            require(resources[resource] is None, f"{resource}: multiple owners")
            resources[resource] = name
    require(bool(instances), "composition: no instances")
    require(memory <= memory_limit, "composition: memory budget exceeded")
    require(cpu <= cpu_limit, "composition: CPU budget exceeded")
    require(all(owner is not None for owner in resources.values()),
            "composition: unowned resource")

    def endpoint(value, direction):
        fields(value, "instance port", "endpoint")
        name = identity(value["instance"], "endpoint instance")
        port_id = identity(value["port"], "endpoint port")
        require(name in instances and port_id in instances[name], "endpoint: unknown port")
        port = instances[name][port_id]
        require(port["direction"] == direction, "endpoint: direction mismatch")
        return (name, port_id), port

    connected = set()
    for binding in array(data["bindings"], "bindings"):
        fields(binding, "source sink", "binding")
        _, source = endpoint(binding["source"], "output")
        sink_key, sink = endpoint(binding["sink"], "input")
        require(sink_key not in connected, "binding: input has multiple producers")
        require((source["contract"], source["version"]) ==
                (sink["contract"], sink["version"]), "binding: incompatible contract")
        connected.add(sink_key)
    for name, ports in instances.items():
        for port_id, port in ports.items():
            require(not port["required"] or (name, port_id) in connected,
                    f"{name}.{port_id}: required input unbound")
    return {"node": node["id"], "instances": len(instances),
            "declared_memory_bytes": memory, "declared_cpu_permille": cpu,
            "resource_owners": resources, "admission": "none"}

def unique_object(pairs):
    result = {}
    for key, value in pairs:
        insert(result, key, value, "JSON object")
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("composition", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.composition.read_text(encoding="utf-8"),
                          object_pairs_hook=unique_object)
        print(json.dumps(validate(data), indent=2, sort_keys=True))
    except (OSError, ValueError, TypeError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
