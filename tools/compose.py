"""Compile a declarative, single-node function composition.

Budgets are declared estimates, not measured execution or schedulability evidence.
No code is loaded or executed by this tool.
"""
import argparse
from graphlib import CycleError, TopologicalSorter
import json
from pathlib import Path
import re
import sys

IDENTITY = re.compile(r"[a-z][a-z0-9_-]{0,63}")
VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
PLACEMENTS = ("distributed", "domain", "zone", "central", "island")
VALUE_LIMITS = {"i32": (-2**31, 2**31-1), "u32": (0, 2**32-1)}
UNIT_LIMITS = {"millidegree_celsius": (-273150, 2**31-1), "permille": (0, 1000),
               "count": (0, 2**32-1)}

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

def reference(value, context):
    return identity(value["id"], context), version(value["version"], context)


def contract_catalog(entries):
    contracts = {}
    for contract in array(entries, "contracts"):
        fields(contract, "id version type unit min max quality clock max_age_ms", "contract")
        key = reference(contract, "contract")
        context = f"contract {key[0]}@{key[1]}"
        value_type = contract["type"]
        require(isinstance(value_type, str) and value_type in VALUE_LIMITS,
                f"{context}: unsupported type")
        unit = contract["unit"]
        require(isinstance(unit, str) and unit in UNIT_LIMITS, f"{context}: unsupported unit")
        type_low, type_high = VALUE_LIMITS[value_type]
        unit_low, unit_high = UNIT_LIMITS[unit]
        low, high = max(type_low, unit_low), min(type_high, unit_high)
        minimum = integer(contract["min"], low, high, f"{context} minimum")
        integer(contract["max"], minimum, high, f"{context} maximum")
        require(contract["quality"] in ("valid_invalid", "valid_invalid_unavailable"),
                f"{context}: unsupported quality model")
        require(contract["clock"] == "node_monotonic", f"{context}: unsupported clock")
        integer(contract["max_age_ms"], 1, 2**32-1, f"{context} maximum age")
        insert(contracts, key, contract, "contracts")
    return contracts


def resolve_dependencies(selected, packages):
    graph = TopologicalSorter()
    for key in sorted(selected):
        dependencies = packages[key][2]
        for dependency in sorted(dependencies):
            require(dependency in selected,
                    f"{key[0]}@{key[1]}: dependency {dependency[0]}@{dependency[1]} not instantiated")
        graph.add(key, *sorted(dependencies))
    try:
        return [{"id": name, "version": release} for name, release in graph.static_order()]
    except CycleError as error:
        cycle = " -> ".join(f"{name}@{release}" for name, release in error.args[1])
        raise CompositionError(f"package dependency cycle: {cycle}") from error


def validate(data):
    require(isinstance(data, dict), "composition: expected object")
    schema = integer(data.get("schema"), 1, 2, "schema")
    package_fields = "id version memory_bytes cpu_permille ports"
    composition_fields = "schema node packages instances bindings"
    if schema == 2:
        composition_fields += " contracts"
        package_fields += " dependencies placements"
    fields(data, composition_fields, "composition")
    contracts = contract_catalog(data["contracts"]) if schema == 2 else {}
    node = data["node"]
    fields(node, "id placement memory_bytes cpu_permille resources", "node")
    identity(node["id"], "node")
    require(node["placement"] in PLACEMENTS, "node: invalid placement")
    memory_limit = integer(node["memory_bytes"], 1, 2**63-1, "node memory")
    cpu_limit = integer(node["cpu_permille"], 1, 1000, "node CPU")
    resources = {}
    for resource in array(node["resources"], "resources"):
        insert(resources, identity(resource, "resource"), None, "resources")

    packages = {}
    for package in array(data["packages"], "packages"):
        fields(package, package_fields, "package")
        key = reference(package, "package")
        dependencies = {}
        if schema == 2:
            placements = array(package["placements"], "package placements")
            require(placements and all(placement in PLACEMENTS for placement in placements),
                    "package: invalid placements")
            require(len(placements) == len(set(placements)), "package: duplicate placement")
            for dependency in array(package["dependencies"], "package dependencies"):
                fields(dependency, "id version", "dependency")
                insert(dependencies, reference(dependency, "dependency"), None, "dependencies")
        integer(package["memory_bytes"], 0, 2**63-1, "package memory")
        integer(package["cpu_permille"], 0, 1000, "package CPU")
        ports = {}
        for port in array(package["ports"], "ports"):
            fields(port, "id direction contract version required", "port")
            require(port["direction"] in ("input", "output"), "port: invalid direction")
            contract_key = (identity(port["contract"], "contract"), version(port["version"], "contract"))
            require(schema == 1 or contract_key in contracts,
                    f"port: contract {contract_key[0]}@{contract_key[1]} unavailable")
            require(type(port["required"]) is bool, "port: required must be boolean")
            require(not port["required"] or port["direction"] == "input",
                    "port: only inputs may be required")
            insert(ports, identity(port["id"], "port"), port, "ports")
        insert(packages, key, (package, ports, dependencies), "packages")

    instances = {}
    instance_packages = {}
    memory = cpu = 0
    for instance in array(data["instances"], "instances"):
        fields(instance, "id package version owns", "instance")
        name = identity(instance["id"], "instance")
        key = (identity(instance["package"], "instance package"),
               version(instance["version"], "instance package"))
        require(key in packages, f"{name}: package version unavailable")
        package, ports, _ = packages[key]
        require(schema == 1 or node["placement"] in package["placements"],
                f"{name}: package does not support node placement")
        insert(instances, name, ports, "instances")
        instance_packages[name] = key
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
    routes = []
    for binding in array(data["bindings"], "bindings"):
        fields(binding, "source sink", "binding")
        source_key, source = endpoint(binding["source"], "output")
        sink_key, sink = endpoint(binding["sink"], "input")
        require(sink_key not in connected, "binding: input has multiple producers")
        require((source["contract"], source["version"]) ==
                (sink["contract"], sink["version"]), "binding: incompatible contract")
        connected.add(sink_key)
        routes.append((source_key, sink_key, (source["contract"], source["version"])))
    for name, ports in instances.items():
        for port_id, port in ports.items():
            require(not port["required"] or (name, port_id) in connected,
                    f"{name}.{port_id}: required input unbound")
    result = {"node": node["id"], "instances": len(instances),
              "declared_memory_bytes": memory, "declared_cpu_permille": cpu,
              "resource_owners": dict(sorted(resources.items())), "admission": "none"}
    if schema == 2:
        result.update({
            "schema": schema,
            "placement": node["placement"],
            "package_order": resolve_dependencies(set(instance_packages.values()), packages),
            "instance_packages": {
                name: {"id": key[0], "version": key[1]}
                for name, key in sorted(instance_packages.items())
            },
            "bindings": [
                {"source": {"instance": source[0], "port": source[1]},
                 "sink": {"instance": sink[0], "port": sink[1]},
                 "contract": {"id": contract[0], "version": contract[1]}}
                for source, sink, contract in sorted(routes)
            ],
            "contracts": [contracts[key] for key in sorted({
                (port["contract"], port["version"])
                for ports in instances.values() for port in ports.values()
            })],
        })
    return result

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
