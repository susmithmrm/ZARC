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


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--kconfig", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--check", type=Path)
    args = parser.parse_args()
    if args.check and args.out:
        parser.error("--check and --out are mutually exclusive")
    try:
        manifest = load_json(args.manifest)
        if not isinstance(manifest, dict):
            raise ValueError("manifest must be an object")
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
