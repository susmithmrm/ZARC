# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""WP01 engineering graph projection. Not a product configuration authority."""
import argparse
import copy
import hashlib
from pathlib import Path

from evidence_io import atomic_write, dumps, load, read_bytes
from target_manifest import generate, reconcile_kconfig, validate

ROOT = Path(__file__).resolve().parents[1]
FEATURES = {"uart", "can", "ipc", "watchdog", "flash", "mcuboot", "pm", "smp", "zbus"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return (dumps(value, sort_keys=True, separators=(",", ":"),
                  ensure_ascii=True) + "\n").encode("utf-8")


def load_json(path):
    return load(path)


def graph(manifest, kconfig=None):
    """Project declared fixture facts; fail contradictions, retain unknowns.

    kconfig, if supplied, is a caller-provided file, not authenticated build
    evidence. No native hardware binding or physical acceptance is inferred.
    """
    if not isinstance(manifest, dict):
        raise ValueError("manifest must be an object")
    if manifest.get("board") != "native_sim/native/64":
        raise ValueError("WP01 prototype restricted to native simulator")
    if set(manifest.get("features", {})) != FEATURES:
        raise ValueError("unknown or missing fixture capability")
    ordered = validate(manifest)
    if manifest.get("benign_runtime") is None and manifest.get("profile_runtime") is None:
        raise ValueError("reference runtime allocation required")
    services = {s["name"]: s for s in manifest["services"]}
    for resource in manifest["resources"]:
        if not services[resource["owners"]["run"]]["supported"]:
            raise ValueError("unsupported runtime resource owner: " + resource["name"])
    native = {"status": "UNRESOLVED", "kconfig_sha256": None, "dts": "UNRESOLVED",
              "build_identity": "UNRESOLVED"}
    if kconfig is not None:
        raw = read_bytes(kconfig) if isinstance(kconfig, (str, Path)) else bytes(kconfig)
        settings = {}
        for line in raw.decode("utf-8").splitlines():
            if line.startswith("CONFIG_") and "=" in line:
                key, value = line.split("=", 1)
            elif line.startswith("# CONFIG_") and line.endswith(" is not set"):
                key, value = line[2:-11], "n"
            else:
                continue
            if key in settings:
                raise ValueError("duplicate Kconfig setting: " + key)
            settings[key] = value
        if settings.get("CONFIG_ZARC_REFERENCE_PROFILE") != dumps(manifest["profile"]):
            raise ValueError("Kconfig reference profile mismatch")
        reconcile_kconfig(manifest, raw)
        native["status"] = "SUPPLIED_KCONFIG_FEATURES_MATCH_NOT_ADMITTED"
        native["kconfig_sha256"] = digest(raw)
    by_id = {s["id"]: s for s in manifest["services"]}
    nodes = [{"id": "service:" + str(s["id"]), "kind": "declared_service",
              "name": s["name"], "required": s["required"], "supported": s["supported"],
              "component_descriptor": "UNRESOLVED", "interface_contracts": "UNRESOLVED",
              "source": "manifest.services"}
             for s in sorted(manifest["services"], key=lambda s: s["id"])]
    edges = [{"dependent": "service:" + str(s["id"]), "prerequisite": "service:" + str(dep),
              "kind": "declared_startup_dependency", "source": "manifest.services.dependencies"}
             for s in sorted(manifest["services"], key=lambda s: s["id"])
             for dep in sorted(s["dependencies"])]
    resources = [{"id": r["name"], "phase_owners": copy.deepcopy(r["owners"]),
                  "runtime_owner": "service:" + str(services[r["owners"]["run"]]["id"]),
                  "native_binding": "UNRESOLVED", "source": "manifest.resources"}
                 for r in sorted(manifest["resources"], key=lambda r: r["name"])]
    result = {
        "schema": 1, "status": "CANDIDATE_GRAPH_NOT_ADMITTED",
        "requirements_baseline": "requirements-v1.0.0",
        "architecture_baseline": "architecture-v1.0.0",
        "target": manifest["target"], "profile": manifest["profile"],
        "manifest_fingerprint": digest(canonical(manifest)),
        "generated_header_sha256": digest(generate(manifest).encode("utf-8")),
        "native": native, "services": nodes, "startup_edges": edges,
        "startup_order": ["service:" + str(i) for i in ordered],
        "required_services": ["service:" + str(i) for i in ordered if by_id[i]["required"]],
        "resources": resources,
        "features": dict(sorted(manifest["features"].items())),
        "declared_tasks": copy.deepcopy(manifest["tasks"]), "declared_budgets": copy.deepcopy(manifest["budgets"]),
        "identity_stages": {"intended": "DECLARED_CANDIDATE", "configured": "UNRESOLVED",
                            "built": "UNRESOLVED", "deployed": "UNRESOLVED", "observed": "UNRESOLVED"},
        "deployment_units": "UNRESOLVED",
        "blockers": ["Approved configuration scope and applicability",
                     "Resolved component descriptors, ports and deployment-unit allocation",
                     "Native DTS and actual binary and runtime inventory reconciliation",
                     "Approved authority, lifecycle and timing/resource budgets"],
    }
    if manifest["profile"] == "companion":
        result["blockers"].append("Aggregate fixture readiness includes power and broker; "
                                  "independent local function admission unverified")
    return result


def verify_projection(candidate, manifest, kconfig=None):
    if canonical(candidate) != canonical(graph(manifest, kconfig)):
        raise ValueError("candidate graph diverges from declared inputs")



def validate_zone_topology(record):
    """Validate a bounded declared native-simulator topology, never actual wiring."""
    def require(ok, message):
        if not ok:
            raise ValueError(message)
    def exact(value, fields, label):
        require(isinstance(value, dict) and set(value) == set(fields),
                "invalid " + label + " fields")
    def ident(value):
        return isinstance(value, str) and 0 < len(value) <= 64 and all(
            c.isascii() and (c.isalnum() or c in "_-") for c in value)
    def identifiers(values, label, maximum=64):
        require(isinstance(values, list) and len(values) <= maximum and
                all(ident(v) for v in values) and len(set(values)) == len(values),
                "invalid " + label)
        return set(values)
    def index(rows, fields, label, maximum=64):
        require(isinstance(rows, list) and 0 < len(rows) <= maximum,
                "invalid " + label + " count")
        indexed = {}
        for row in rows:
            exact(row, fields, label)
            require(ident(row["id"]) and row["id"] not in indexed,
                    "duplicate or invalid " + label + " identity")
            indexed[row["id"]] = row
        return indexed
    exact(record, ("schema", "status", "board", "controllers", "domains", "endpoints",
                   "mandatory_endpoints", "routes", "wake_sources"), "topology")
    require(type(record["schema"]) is int and record["schema"] == 1, "invalid schema")
    require(record["status"] == "CANDIDATE_NOT_ADMITTED" and
            record["board"] == "native_sim/native/64", "topology is simulator-only")
    controllers = index(record["controllers"], ("id", "sleep_states"), "controller", 16)
    for row in controllers.values():
        states = identifiers(row["sleep_states"], "sleep states", 3)
        require("RUN" in states and states <= {"RUN", "IDLE", "SUSPENDED"},
                "unsupported sleep state")
    domains = index(record["domains"], ("id", "owner", "requires", "feedback_policy",
                                        "unavailable_policy"), "power domain")
    for row in domains.values():
        require(ident(row["owner"]) and row["owner"] in controllers, "unknown power owner")
        dependencies = identifiers(row["requires"], "domain prerequisites")
        require(dependencies <= set(domains) and row["id"] not in dependencies,
                "invalid power dependency")
        require(row["feedback_policy"] == "VALID_REQUIRED" and
                row["unavailable_policy"] == "UNAVAILABLE_NO_EFFECT",
                "power validity and fallback must remain explicit")
    # Deterministic topological order; a prerequisite precedes its dependent.
    pending = set(domains)
    order = []
    while pending:
        ready = sorted(d for d in pending if set(domains[d]["requires"]) <= set(order))
        require(bool(ready), "cyclic power dependency")
        order.extend(ready)
        pending.difference_update(ready)
    endpoints = index(record["endpoints"], ("id", "owner", "domain", "resource", "kind"),
                      "endpoint")
    resources = set()
    for row in endpoints.values():
        require(ident(row["owner"]) and row["owner"] in controllers and
                ident(row["domain"]) and row["domain"] in domains,
                "unknown endpoint owner or domain")
        require(domains[row["domain"]]["owner"] == row["owner"], "endpoint/domain owner mismatch")
        require(ident(row["resource"]) and row["resource"] not in resources,
                "duplicate exclusive resource")
        require(row["kind"] in ("OBSERVATION", "WAKE_OBSERVATION"), "unsupported endpoint kind")
        resources.add(row["resource"])
    mandatory = identifiers(record["mandatory_endpoints"], "mandatory endpoints")
    require(bool(mandatory) and mandatory <= set(endpoints), "missing mandatory endpoint")
    routes = record["routes"]
    require(isinstance(routes, list) and len(routes) <= 64, "invalid route count")
    pairs = set()
    for row in routes:
        exact(row, ("endpoint", "source", "consumer", "policy"), "route")
        require(all(ident(row[k]) for k in ("endpoint", "source", "consumer")) and
                row["endpoint"] in endpoints and row["source"] in controllers and
                row["consumer"] in controllers, "unknown route identity")
        require(endpoints[row["endpoint"]]["owner"] == row["source"] and
                row["source"] != row["consumer"] and row["policy"] == "READ_ONLY",
                "contradictory or non-observation route")
        pair = (row["endpoint"], row["consumer"])
        require(pair not in pairs, "duplicate route")
        pairs.add(pair)
    wakes = record["wake_sources"]
    require(isinstance(wakes, list) and len(wakes) <= 64, "invalid wake source count")
    covered = set()
    wake_states = {cid: set() for cid in controllers}
    for row in wakes:
        exact(row, ("endpoint", "owner", "states", "quality_policy"), "wake source")
        require(ident(row["endpoint"]) and row["endpoint"] in endpoints and
                ident(row["owner"]) and row["owner"] in controllers and
                row["endpoint"] not in covered, "unknown or duplicate wake source")
        endpoint = endpoints[row["endpoint"]]
        require(endpoint["kind"] == "WAKE_OBSERVATION" and endpoint["owner"] == row["owner"],
                "wake source owner or kind mismatch")
        states = identifiers(row["states"], "wake states", 2)
        require(bool(states) and states <= set(controllers[row["owner"]]["sleep_states"]) - {"RUN"}
                and row["quality_policy"] == "VALID_REQUIRED_UNKNOWN_UNAVAILABLE",
                "unsupported wake state or quality policy")
        covered.add(row["endpoint"])
        wake_states[row["owner"]].update(states)
    require(covered == {eid for eid, row in endpoints.items() if row["kind"] == "WAKE_OBSERVATION"},
            "missing wake-source allocation")
    require(all(set(row["sleep_states"]) - {"RUN"} == wake_states[cid]
                for cid, row in controllers.items()), "sleep state without allocated wake source")
    return {"schema": 1, "status": "TOPOLOGY_DECLARATION_VALIDATED_NOT_ADMITTED",
            "topology_sha256": digest(canonical(record)), "power_start_order": order,
            "controllers": len(controllers), "domains": len(domains), "endpoints": len(endpoints),
            "mandatory_endpoints": len(mandatory), "routes": len(pairs), "wake_sources": len(covered),
            "physical_validation_asserted": False, "approval_asserted": False,
            "limitations": ["Actual wiring, mandatory endpoint completeness and native bindings remain open.",
                            "Power sequence, feedback, electrical protection and wake timing are unverified."]}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--kconfig", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--check", type=Path)
    parser.add_argument("--topology", action="store_true", help="validate an isolated topology declaration")
    args = parser.parse_args()
    if args.check and args.out:
        parser.error("--check and --out are mutually exclusive")
    try:
        manifest = load_json(args.manifest)
        if not isinstance(manifest, dict):
            raise ValueError("manifest must be an object")
        if args.topology:
            if args.kconfig or args.check:
                parser.error("--topology is not a Kconfig/projection check")
            result = validate_zone_topology(manifest)
        else:
            result = graph(manifest, args.kconfig)
        if args.check:
            verify_projection(load_json(args.check), manifest, args.kconfig)
        elif args.out:
            atomic_write(args.out, canonical(result))
        else:
            print(canonical(result).decode("utf-8"), end="")
    except (KeyError, TypeError, ValueError, OSError) as error:
        parser.exit(1, "Rejected: " + str(error) + "\n")


if __name__ == "__main__":
    main()
