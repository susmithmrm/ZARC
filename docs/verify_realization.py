# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Check proposed architecture allocation, not semantic or product acceptance."""
import copy
import csv
import importlib.util
import json
import math
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath, PureWindowsPath

ROOT = Path(__file__).resolve().parents[1]
ARCH = ROOT / "docs/architecture"
REAL = ROOT / "docs/realization"
# Maintained checker changes require exact re-review; frozen observations stay unchanged.
MAINTAINED_SOURCE_BLOBS = {
    "tools/target_manifest.py": "0749c01fec8856c0f778ffd6738d845949c142f1",
    "platform/zephyr/runtime/src/main.c": "e36e9c50466766fb88e675f429beae624da5d3b1",
    "platform/zephyr/runtime/src/provider_fixture.c": "44dcd9cd8ac89d62b282b8fcd0f8057f572dafc6",
    # RF06 changes startup only, not the E17 periodic-completion anchor.
    "src/runtime.c": "62f9f19576c94780d6fde0ce1277e72c5b77c084",
}
SOURCE_REVIEW_BLOBS = {
    "platform/zephyr/runtime/src/main.c": "1103ad4892cdf5a1068bae6f9e1232a511a31a80",
    "platform/zephyr/runtime/src/provider_fixture.c": "72bb770e4aebe9a32eca7d031fb25c58f94f0e6e",
    "src/runtime.c": "a305138e05e2ffffbca7fcc6f2d08edbd77827de",
    "tools/target_manifest.py": "bd988a3500d6d8d963578724f952141c863cdd29",
}


class ValidationError(ValueError):
    """A realization invariant or repository-input constraint was violated."""


def _require(condition, message):
    if not condition:
        raise ValidationError(message)


def _repository_root(root):
    try:
        resolved = Path(root).resolve(strict=True)
    except (OSError, RuntimeError, TypeError) as error:
        raise ValidationError(f"invalid repository root {root!s}: {error}") from error
    _require(resolved.is_dir(), f"repository root is not a directory: {resolved}")
    return resolved


def resolve_repo_path(root, value, *, directory=False):
    """Resolve a canonical repository-relative POSIX path within *root*."""
    root = _repository_root(root)
    _require(isinstance(value, str) and bool(value),
             "repository path must be a nonempty string")
    _require("\x00" not in value, "repository path contains a NUL byte")
    _require("\\" not in value,
             f"repository path must use POSIX separators: {value!r}")
    posix = PurePosixPath(value)
    windows = PureWindowsPath(value)
    _require(not posix.is_absolute() and not windows.drive and not windows.root,
             f"repository path must be relative: {value!r}")
    _require(".." not in posix.parts,
             f"repository path must not contain traversal: {value!r}")
    _require(bool(posix.parts) and posix.as_posix() == value,
             f"repository path is not canonical POSIX form: {value!r}")
    try:
        resolved = root.joinpath(*posix.parts).resolve(strict=True)
    except (OSError, RuntimeError) as error:
        raise ValidationError(f"unresolvable repository path {value!r}: {error}") from error
    try:
        resolved.relative_to(root)
    except ValueError as error:
        raise ValidationError(f"resolved repository path escapes root: {value!r}") from error
    _require(resolved.is_dir() if directory else resolved.is_file(),
             f"repository path is not a {'directory' if directory else 'file'}: {value!r}")
    return resolved


def read_repo_text(root, value):
    path = resolve_repo_path(root, value)
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise ValidationError(f"cannot read repository text {value!r}: {error}") from error


def read_repo_bytes(root, value):
    path = resolve_repo_path(root, value)
    try:
        return path.read_bytes()
    except OSError as error:
        raise ValidationError(f"cannot read repository file {value!r}: {error}") from error


def load_json(root, value):
    def unique(pairs):
        result = {}
        for key, item in pairs:
            _require(key not in result, f"duplicate JSON field {key!r} in {value!r}")
            result[key] = item
        return result

    def nonfinite(token):
        raise ValidationError(f"nonfinite JSON number {token!r} in {value!r}")

    def finite_float(token):
        number = float(token)
        _require(math.isfinite(number), f"nonfinite JSON number {token!r} in {value!r}")
        return number

    try:
        result = json.loads(read_repo_text(root, value), object_pairs_hook=unique,
                            parse_constant=nonfinite, parse_float=finite_float)
    except json.JSONDecodeError as error:
        raise ValidationError(f"invalid JSON in {value!r}: {error}") from error
    _require(isinstance(result, dict), f"repository JSON must be an object: {value!r}")
    return result


def load_csv(root, value, key, fields=None):
    path = resolve_repo_path(root, value)
    try:
        with path.open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            _require(fields is None or reader.fieldnames == fields,
                     f"CSV schema mismatch in {value!r}")
            rows = list(reader)
    except (OSError, UnicodeError, csv.Error) as error:
        raise ValidationError(f"cannot read repository CSV {value!r}: {error}") from error
    _require(all(None not in row and None not in row.values() for row in rows),
             f"malformed CSV row in {value!r}")
    try:
        result = {row[key]: row for row in rows}
    except KeyError as error:
        raise ValidationError(f"missing CSV key column {key!r} in {value!r}") from error
    _require(len(result) == len(rows), f"duplicate CSV key in {value!r}: {key}")
    return result


def _load_tool(root, name):
    path = resolve_repo_path(root, f"tools/{name}.py")
    module_name = f"_zarc_realization_{name}"
    spec = importlib.util.spec_from_file_location(module_name, path)
    _require(spec is not None and spec.loader is not None,
             f"cannot load repository tool: tools/{name}.py")
    module = importlib.util.module_from_spec(spec)
    # Validate each checkout with its own helpers, never a cached module from another root.
    local_modules = {item.stem for item in path.parent.glob("*.py")}
    saved_modules = {key: sys.modules.pop(key) for key in local_modules if key in sys.modules}
    search_path = str(path.parent)
    sys.path.insert(0, search_path)
    try:
        spec.loader.exec_module(module)
    finally:
        if sys.path and sys.path[0] == search_path:
            del sys.path[0]
        for key in local_modules:
            sys.modules.pop(key, None)
        sys.modules.update(saved_modules)
    return module


def _reject_cycles(dependencies, label):
    for node, children in dependencies.items():
        for child in children:
            _require(child in dependencies,
                     f"{label} references unknown ID {child!r} from {node!r}")
    state = {}
    for start in dependencies:
        if state.get(start):
            continue
        state[start] = 1
        stack = [(start, iter(dependencies[start]))]
        while stack:
            node, children = stack[-1]
            try:
                child = next(children)
            except StopIteration:
                state[node] = 2
                stack.pop()
                continue
            if state.get(child) == 1:
                raise ValidationError(f"{label} cycle detected at {child!r}")
            if state.get(child) is None:
                state[child] = 1
                stack.append((child, iter(dependencies[child])))


def check_selection_cycles(rules):
    dependencies = {
        key: list(rule["prerequisites"]) + [
            item["require"] for item in rule["conditional_dependencies"]
        ]
        for key, rule in rules.items()
    }
    _reject_cycles(dependencies, "selection prerequisite graph")


def check_service_dependencies(proposed):
    nodes = proposed["service_dependencies"]
    dependencies = {node["id"]: node["requires"] for node in nodes}
    _require(len(dependencies) == len(nodes), "duplicate service dependency node ID")
    _reject_cycles(dependencies, "service dependency graph")
    return dependencies


def check_graph(graph, component_ids):
    nodes = {node["id"]: node for node in graph["nodes"]}
    _require(len(nodes) == len(graph["nodes"]), "duplicate first-slice graph node ID")
    _require(all(node["component"] in component_ids for node in nodes.values()),
             "first-slice graph references an unknown component ID")
    _require(graph["status"] == "PROPOSED_MINIMUM_CORE_NOT_RESOLVED_BUILD",
             "invalid first-slice graph state")
    dependencies = {key: [] for key in nodes}
    for owner, prerequisite in graph["startup_edges"]:
        _require(owner in nodes and prerequisite in nodes,
                 f"first-slice graph references unknown node: {(owner, prerequisite)}")
        _require(prerequisite not in dependencies[owner],
                 f"duplicate first-slice startup edge: {(owner, prerequisite)}")
        dependencies[owner].append(prerequisite)
    _reject_cycles(dependencies, "first-slice startup graph")
    resource_ids = set()
    for resource in graph["resources"]:
        _require(resource["id"] not in resource_ids,
                 f"duplicate first-slice resource ID: {resource['id']}")
        resource_ids.add(resource["id"])
        _require(set(resource["phase_owners"]) == {
            "reset", "boot", "run", "maintenance", "shutdown"},
            f"invalid resource phase owners: {resource['id']}")
        _require(all(isinstance(value, str) and value
                     for value in resource["phase_owners"].values()),
                 f"empty resource phase owner: {resource['id']}")
        _require(resource["run_authority"] in nodes
                 and resource["device_executor"] in nodes,
                 f"resource references unknown graph node: {resource['id']}")
    allocated = [member for unit in graph["deployment_units"] for member in unit["members"]]
    _require(len(allocated) == len(set(allocated)) and set(allocated) == set(nodes),
             "first-slice deployment units must allocate every node exactly once")
    _require(all(unit["replacement_policy"].startswith("OPEN")
                 for unit in graph["deployment_units"]),
             "first-slice replacement policy is not open")
    _require(graph["unresolved_actual_features"],
             "first-slice actual features must remain unresolved")
    return {"nodes": len(nodes), "startup_edges": len(graph["startup_edges"]),
            "resources": len(resource_ids), "deployment_units": len(graph["deployment_units"])}


def check(catalog, interface_catalog, canonical, allocation, root=ROOT):
    _require(set(canonical) == set(allocation),
             "canonical and allocation requirement IDs differ")
    components = {component["id"]: component for component in catalog["components"]}
    interfaces = {interface["id"]: interface for interface in interface_catalog["interfaces"]}
    _require(len(components) == len(catalog["components"]), "duplicate component ID")
    _require(len(interfaces) == len(interface_catalog["interfaces"]), "duplicate interface ID")
    owners = {}
    for cid, component in components.items():
        _require(component["requirements"] and component["candidate_paths"]
                 and component["interfaces"], f"incomplete component: {cid}")
        _require(component["responsibility"] and component["placement"]
                 and component["verification_design"], f"incomplete component design: {cid}")
        _require(component["status"] == "PROPOSED_FOR_REVIEW",
                 f"invalid component state: {cid}")
        _require(len(component["interfaces"]) == len(set(component["interfaces"])),
                 f"duplicate component interface: {cid}")
        for path in component["candidate_paths"]:
            resolve_repo_path(root, path)
        for iid in component["interfaces"]:
            _require(iid in interfaces and cid in interfaces[iid]["participants"],
                     f"unknown or inconsistent component interface: {(cid, iid)}")
        review = {item["requirement"]: item for item in component["design_review"]}
        _require(len(review) == len(component["design_review"]),
                 f"duplicate component design review: {cid}")
        _require(set(review) == set(component["requirements"]),
                 f"component review/requirement mismatch: {cid}")
        for item in review.values():
            _require(item["realization"].strip(), f"empty realization review: {cid}")
            _require(item["disposition"] == "OPEN_REVIEW_AND_EVIDENCE",
                     f"invalid design review disposition: {cid}")
            _require(item["scope_proposal"] in (
                "CONFIGURATION", "PORTFOLIO", "RELEASE", "PROGRAM",
                "CONFIGURATION_AND_PROGRAM", "SELECTED_SCOPE_REQUIRES_APPROVAL"),
                f"invalid scope proposal: {cid}")
        for rid in component["requirements"]:
            _require(rid in canonical and rid not in owners,
                     f"unknown or duplicate requirement allocation: {rid}")
            owners[rid] = cid
            allocated, requirement = allocation[rid], canonical[rid]
            verification = review[rid]["verification_reference"]
            _require((verification["id"], verification["method"], verification["gate"]) == (
                requirement["Verification_ID"], requirement["Method"], requirement["Gate"]),
                f"verification reference mismatch: {rid}")
            _require(verification["status"] == "NOT RUN" and verification["acceptance_source"],
                     f"invalid verification state: {rid}")
            _require(allocated["Implementation unit"] == f"{cid} — {component['name']}",
                     f"implementation unit mismatch: {rid}")
            _require(allocated["Host-based verification work product"]
                     == component["verification_design"],
                     f"verification work product mismatch: {rid}")
            _require((allocated["Design"], allocated["Responsible role"],
                      allocated["Acceptance condition"], allocated["Verification ID"]) == (
                requirement["Design_ref"], requirement["Owner"],
                requirement["Acceptance"], requirement["Verification_ID"]),
                f"derived allocation mismatch: {rid}")
    _require(set(owners) == set(canonical), "unallocated requirement")
    for iid, interface in interfaces.items():
        _require(all(interface[key] for key in (
            "name", "authority", "data", "execution", "failure", "verification", "version")),
            f"incomplete interface: {iid}")
        _require(len(interface["participants"]) >= 2
                 and len(interface["participants"]) == len(set(interface["participants"])),
                 f"invalid interface participants: {iid}")
        for cid in interface["participants"]:
            _require(cid in components and iid in components[cid]["interfaces"],
                     f"unknown or inconsistent interface participant: {(iid, cid)}")
    return len(owners), len(components), len(interfaces)


def _must_reject(function, message):
    try:
        function()
    except ValidationError:
        return
    raise ValidationError(message)


def validate(root=ROOT):
    """Validate a repository snapshot and return structured success details."""
    root = _repository_root(root)
    manifest = load_json(root, "docs/architecture/BASELINE.json")
    realization_baseline = "requirements-v1.0.0"
    catalog = load_json(root, "docs/realization/component-catalog.json")
    interface_catalog = load_json(root, "docs/realization/interface-catalog.json")
    _require(catalog["baseline"] == realization_baseline, "catalog baseline mismatch")
    _require(catalog["status"] == interface_catalog["status"] == "PROPOSED_FOR_REVIEW",
             "invalid realization catalog state")
    canonical = load_csv(root, "docs/architecture/12-Requirements-Verification.csv", "ID", [
        "ID", "Parent", "Profiles", "Requirement", "Design_ref", "Verification_ID", "Method",
        "Acceptance", "Gate", "Owner", "Status", "Evidence"])
    allocation = load_csv(root, "docs/architecture/realization/17-Development-Allocation.csv",
                          "Requirement", [
        "Requirement", "Design", "Responsible role", "Implementation unit", "Acceptance condition",
        "Host-based verification work product", "Final evidence environment", "Verification ID", "Status"])
    _require(len(canonical) == manifest["requirements"],
             "canonical requirement count mismatch")
    allocation_count, component_count, interface_count = check(
        catalog, interface_catalog, canonical, allocation, root)

    # Verify derived predicate coverage and conditional timing arithmetic without accepting any target.
    selection = load_json(root, "docs/realization/selection-model.json")
    rules = {rule["expression"]: rule for rule in selection["rules"]}
    _require(selection["baseline"] == realization_baseline, "selection baseline mismatch")
    _require(selection["status"] == "DESIGN_PROPOSAL_NOT_ADMISSION",
             "invalid selection model state")
    _require(len(rules) == len(selection["rules"]), "duplicate selection rule ID")
    _require(set(rules) == {row["Profiles"] for row in canonical.values()},
             "selection dictionary mismatch")
    dictionary = dict(re.findall(
        r"(?m)^\| `([^`]+)` \| (.+?) \|$",
        read_repo_text(root, "docs/architecture/09-Verification-Engineering.md")))
    _require(set(dictionary) == set(rules), "verification dictionary mismatch")
    required_portfolio = {"ZARC-" + suffix for suffix in (
        "PL-006", "SUP-015", "SUP-016", "SUP-018", "ADOPT-001", "ADOPT-022",
        "ADOPT-039", "ADOPT-042", "ADOPT-044", "ADOPT-082")}
    _require(set(selection["portfolio_nonwaivable"]) == required_portfolio,
             "portfolio nonwaivable set mismatch")
    reviewed = {item["requirement"]: item for component in catalog["components"]
                for item in component["design_review"]}
    _require({rid for rid, review in reviewed.items() if review["portfolio_nonwaivable"]}
             == required_portfolio, "portfolio review coverage mismatch")
    _require(all(review["scope_resolution"].startswith("OPEN") for review in reviewed.values()),
             "scope resolution is not open")
    for rule in rules.values():
        _require(rule["frozen_interpretation"] == dictionary[rule["expression"]],
                 f"frozen interpretation mismatch: {rule['expression']}")
        _require(rule["review_status"] == "OPEN",
                 f"selection rule is not open: {rule['expression']}")
        _require(rule["fact_provenance"], f"missing fact provenance: {rule['expression']}")
        _require(all(item["require"] in rules and item["when"]
                     for item in rule["conditional_dependencies"]),
                 f"invalid conditional dependency: {rule['expression']}")
        _require(rule["operator"] in ("FACT", "AND", "OR", "ASSIGNED_SCOPE"),
                 f"unknown selection operator: {rule['expression']}")
        _require(rule["inputs"], f"missing selection inputs: {rule['expression']}")
        _require(all(prerequisite in rules and prerequisite != rule["expression"]
                     for prerequisite in rule["prerequisites"]),
                 f"invalid selection prerequisite: {rule['expression']}")
    check_selection_cycles(rules)

    reference = load_json(root, "docs/realization/reference-design.json")
    _require(reference["status"] == "DESIGN_PROPOSAL_NOT_ADMISSION",
             "invalid reference design state")
    _require(reference["baseline"] == realization_baseline, "reference baseline mismatch")
    timing = _load_tool(root, "timing_analysis")
    targets = resolve_repo_path(root, "config/targets", directory=True)
    expected = {path.relative_to(root).as_posix()
                for path in targets.glob("native-sim-*.json") if path.is_file()}
    _require({target["manifest"] for target in reference["configuration_analysis"]} == expected,
             "configuration analysis manifest set mismatch")
    for target in reference["configuration_analysis"]:
        source = load_json(root, target["manifest"])
        _require(source["tasks"] == target["declared_tasks"],
                 f"declared timing tasks mismatch: {target['manifest']}")
        _require(source["budgets"] == target["declared_budgets"],
                 f"declared timing budgets mismatch: {target['manifest']}")
        _require(target["admission"] == "BLOCKED_UNPROVEN_ASSUMPTIONS",
                 f"invalid timing admission state: {target['manifest']}")
        conditional = timing.analyze(
            source["tasks"], uniprocessor=True, fully_preemptive=True,
            no_self_suspension=True)
        for item in target["conditional_results"]:
            actual = conditional[item["name"]]
            _require(actual["response_us"] == item["conditional_response_us"],
                     f"conditional response mismatch: {item['name']}")
            _require(actual["deadline_us"] == item["deadline_us"],
                     f"conditional deadline mismatch: {item['name']}")
            _require(actual["admitted"] == item["conditional_converged"],
                     f"conditional convergence mismatch: {item['name']}")
            _require(item["conditional_margin_us"]
                     == actual["deadline_us"] - actual["response_us"],
                     f"conditional margin mismatch: {item['name']}")
        try:
            timing.analyze(source["tasks"], uniprocessor=True, fully_preemptive=True,
                           no_self_suspension=False)
        except ValueError:
            pass
        else:
            raise ValidationError("unsupported actual suspension accepted")

    first_slice = reference["first_slice"]
    _require(first_slice["status"] == "DESIGN_PROPOSAL_NOT_ADMISSION",
             "invalid first-slice state")
    source = load_json(root, first_slice["source_manifest"])
    _require(first_slice["endpoint"] == source["benign_runtime"],
             "first-slice endpoint mismatch")
    families = {interface["id"] for interface in interface_catalog["interfaces"]}
    ports = first_slice["ports"]
    _require(len({port["id"] for port in ports}) == len(ports), "duplicate first-slice port ID")
    for port in ports:
        _require(port["family"] in families and port["max_pending"] > 0,
                 f"invalid first-slice port family or capacity: {port['id']}")
        _require(port["approval"] == "OPEN" and port["limit_kind"],
                 f"invalid first-slice port state: {port['id']}")
        _require(port["deadline_ms"] is None or port["deadline_ms"] > 0,
                 f"invalid first-slice port deadline: {port['id']}")
        _require(all(port[key] for key in (
            "producer", "consumer", "kind", "fields", "overflow", "initial", "test")),
            f"incomplete first-slice port: {port['id']}")

    # Evaluate illustrative tri-state expression semantics; no actual applicability verdict.
    selection_tools = _load_tool(root, "architecture_selection")
    evaluate = selection_tools.evaluate
    selection_blockers = selection_tools.blockers
    selection_report = selection_tools.report

    def blockers(facts):
        return selection_blockers(rules, facts)

    _require(evaluate(rules["SELECTED:EDGE_AI_OR_EXTERNAL_AI"], {}) is None,
             "unknown AI selection example failed")
    _require(evaluate(rules["SELECTED:EDGE_AI_OR_EXTERNAL_AI"],
                      {"capability.EDGE_AI": False, "capability.EXTERNAL_AI": True}) is True,
             "external AI selection example failed")
    _require(evaluate(rules["SELECTED:EDGE_AI_OR_EXTERNAL_AI"],
                      {"capability.EDGE_AI": False}) is None,
             "partial AI selection example failed")
    _require(evaluate(rules["SELECTED:ZONE"], {"profile.Z": True}) is True,
             "zone selection example failed")
    _require(evaluate(rules["C:UART"], {"profile.C": True}) is None,
             "partial UART selection example failed")
    _require(("SELECTED:BROKER", "SELECTED:HOST")
             in blockers({"capability.BROKER": True}), "broker blocker example failed")
    _require(("SELECTED:COORDINATED_UPDATE", "SELECTED:UPDATE") in blockers(
        {"capability.COORDINATED_UPDATE": True, "capability.UPDATE": False}),
        "coordinated update blocker example failed")
    _require(evaluate(rules["ALL"], {}) is None, "unassigned ALL example failed")
    _require(evaluate(rules["ALL"], {"approved_requirement_scope_assignment": False}) is None,
             "false scope assignment example failed")
    _require(evaluate(rules["G1-C-LAB"], {
        "profile.C": True, "approved_reference_scope.G1-C-LAB": True,
        "approved_reference_scope.physical_bench": False,
        "resolved_bindings.uart_admitted": False}) is False, "lab selection example failed")
    _require(("SELECTED:TSN", "SELECTED:TIME_SYNC")
             in blockers({"capability.TSN": True, "capability.ETHERNET": True}),
             "TSN blocker example failed")
    _require(("SELECTED:TSN", "SELECTED:TIME_SYNC") not in blockers({
        "capability.TSN": True, "capability.ETHERNET": True,
        "approved_tsn.schedule_requires_time_sync": False}),
        "resolved TSN blocker example failed")
    _require(("SELECTED:SCORE", "SELECTED:HOST")
             in blockers({"capability.SCORE": True}), "score blocker example failed")
    _require(("SELECTED:CYCLIC_SIGNALS", "approved_signal_transport.applicable")
             in blockers({"capability.CYCLIC_SIGNALS": True}),
             "cyclic signal blocker example failed")

    _require(reference["implementation_order"] == ["companion", "edge", "zonal", "integrated"],
             "implementation order mismatch")
    profiles = reference["profile_realization"]
    _require([profile["profile"] for profile in profiles] == reference["implementation_order"],
             "profile realization order mismatch")
    for profile in profiles:
        candidate = load_json(root, profile["manifest"])
        _require(candidate["profile"] == profile["profile"],
                 f"profile manifest mismatch: {profile['profile']}")
        runtime = candidate.get("profile_runtime") or candidate["benign_runtime"]
        endpoints = runtime.get("endpoint_ids") or [runtime["endpoint_id"]]
        _require(profile["endpoint_ids"] == endpoints,
                 f"profile endpoint mismatch: {profile['profile']}")
        _require(set(profile["local_ports"]) == {port["id"] for port in ports},
                 f"profile local port mismatch: {profile['profile']}")
        _require(set(profile["selected_design_families"]) <= families,
                 f"unknown profile design family: {profile['profile']}")
        _require(all(profile[key] for key in (
            "interaction", "dependencies", "unresolved", "verification")),
                 f"incomplete profile realization: {profile['profile']}")
    cross_ports = {port["id"]: port for port in reference["cross_profile_ports"]}
    _require(len(cross_ports) == len(reference["cross_profile_ports"]),
             "duplicate cross-profile port ID")
    for port in cross_ports.values():
        _require(port["family"] in families
                 and port["status"] == "OPEN_REVIEW_AND_ALLOCATION",
                 f"invalid cross-profile port: {port['id']}")
        _require(port["bounds"].startswith("OPEN") and port["fields"] and port["failure"],
                 f"incomplete cross-profile port: {port['id']}")
        _require(port["requirements"] and set(port["requirements"]) <= set(canonical),
                 f"invalid cross-profile requirements: {port['id']}")
    for profile in profiles:
        _require(set(profile["cross_profile_ports"] + profile["optional_cross_profile_ports"])
                 <= set(cross_ports), f"unknown profile cross-port: {profile['profile']}")
        _require(not set(profile["cross_profile_ports"])
                 & set(profile["optional_cross_profile_ports"]),
                 f"conflicting profile cross-ports: {profile['profile']}")
        _require(profile["local_port_instantiation"]
                 and profile["profile_contract_status"].startswith("OPEN"),
                 f"invalid profile contract state: {profile['profile']}")
        if profile["profile"] == "edge":
            _require(not profile["cross_profile_ports"], "edge cross-profile ports must be empty")
    for finding in reference["retained_source_review"]:
        _require(finding["status"] == "OPEN" and finding["direction"] and finding["finding"],
                 "invalid retained source review")
        _require(set(finding["requirements"]) <= set(canonical),
                 "retained source review references an unknown requirement")
        for path in finding["files"]:
            resolve_repo_path(root, path)

    companion = load_json(root, "docs/realization/companion-admission.json")
    _require(companion["baseline"] == realization_baseline
             and companion["status"] == "NOT_ADMITTED", "invalid companion admission state")
    candidate = load_json(root, companion["manifest"])
    _require(candidate["profile"] == "companion", "companion manifest profile mismatch")
    for key, value in companion["declared"].items():
        _require(candidate[key] == value, f"companion declaration mismatch: {key}")

    # Pin the reviewed source observations; update and re-review when source changes.
    evidence = {item["id"]: item for item in companion["evidence"]}
    _require(len(evidence) == len(companion["evidence"]), "duplicate evidence ID")
    for item in evidence.values():
        path = resolve_repo_path(root, item["path"])
        raw = path.read_bytes()
        digest = subprocess.run(
            ["git", "hash-object", "--path=" + item["path"], str(path)],
            cwd=root, check=True, capture_output=True, text=True,
        ).stdout.strip()
        expected = MAINTAINED_SOURCE_BLOBS.get(item["path"], item["git_blob_sha"])
        _require(digest == expected,
                 "reviewed source changed: " + item["path"])
        if "source_review_git_blob_sha" in item:
            _require(item["source_review_git_blob_sha"] == SOURCE_REVIEW_BLOBS.get(item["path"]),
                     "source review historical identity changed: " + item["path"])
        if item["id"] == "E17":
            _require(item.get("source_review_git_blob_sha") == "a305138e05e2ffffbca7fcc6f2d08edbd77827de",
                     "RF06 historical E17 identity changed")
        _require(item["anchor"] in raw.decode("utf-8"),
                 "reviewed source anchor missing: " + item["id"])
    facts = {fact["key"]: fact["value"] for fact in companion["selection"]["facts"]}
    _require(len(facts) == len(companion["selection"]["facts"]), "duplicate selection fact ID")
    _require(all(type(value) is bool for value in facts.values()),
             "selection facts must be boolean")
    _require(all(set(fact["evidence"]) <= set(evidence) and fact["evidence"]
                 for fact in companion["selection"]["facts"]),
             "selection fact references unknown or missing evidence")
    _require(set(facts) <= {key for rule in rules.values() for key in rule["inputs"]},
             "selection fact references an unknown input")
    observations = {row["expression"]: row["candidate_value"]
                    for row in companion["selection"]["observations"]}
    _require(len(observations) == len(companion["selection"]["observations"]) == len(rules),
             "selection observation ID mismatch")
    _require(observations == {key: evaluate(rule, facts) for key, rule in rules.items()},
             "selection observation mismatch")
    derived = selection_report(selection, list(canonical.values()), catalog, companion)
    _require(derived["expression_results"] == observations,
             "derived expression result mismatch")
    _require(len(derived["requirements"]) == len(canonical),
             "derived requirement count mismatch")
    _require(all(row["applicability_approval"] == "OPEN" and row["acceptance"] == "NOT RUN"
                 for row in derived["requirements"]), "invalid derived requirement state")
    _require(observations["ALL"] is None and observations["G1-C-LAB"] is False,
             "unexpected companion selection verdict")
    _require(observations["SELECTED:BROKER"] is None
             and observations["SELECTED:TRANSPORT"] is None,
             "unexpected companion capability verdict")
    _require(all(context["allocation"] == "OPEN" and set(context["evidence"]) <= set(evidence)
                 for context in companion["actual_contexts"]),
             "invalid actual context state or evidence")
    _require(all(queue["slots"] > 0 and queue["evidence"] in evidence
                 for queue in companion["queues"]), "invalid companion queue evidence")
    _require({queue["name"]: queue["slots"] for queue in companion["queues"]} == {
        "commands": 2, "replies": 2, "lab_queue": 2, "zarc_observations": 4},
        "companion queue allocation mismatch")
    proposed = companion["proposed"]
    dependencies = check_service_dependencies(proposed)

    def closure(node):
        return {node} | set().union(*(closure(child) for child in dependencies[node]))

    _require(not closure("local_authority") & {
        "remote_session", "lab_link", "guest_policy", "maintenance", "local_catalog"},
        "local authority depends on a remote or guest service")
    local_ports = {port["id"] for port in first_slice["ports"]}
    remote_ports = {port["id"] for port in reference["cross_profile_ports"]}
    _require(all(port["family"] in families
                 and set(port["instances"]) <= local_ports | remote_ports
                 and port["capacity"] and port["failure"] for port in proposed["ports"]),
             "invalid proposed companion port")
    _require(all(not budget["approved"] and budget["method"] and budget["owner"]
                 for budget in proposed["budgets"]), "invalid proposed companion budget state")
    _require({gate["id"] for gate in companion["gates"]} == {
        "A01", "A02", "A03", "A04", "A05", "A06", "A07"},
        "companion gate set mismatch")
    _require(all(gate["status"] in ("OPEN", "BLOCKED") and gate["exit"]
                 for gate in companion["gates"]), "invalid companion gate state")
    _require(all(case["status"] == "NOT RUN" and set(case["requirements"]) <= set(canonical)
                 and case["plan"] and case["review"]
                 for case in companion["verification_plan"]),
             "invalid companion verification plan state")
    _require(len({case["id"] for case in companion["verification_plan"]})
             == len(companion["verification_plan"]), "duplicate companion verification case ID")

    lifecycle = reference["lifecycle_model"]
    edges = {(transition["from"], transition["to"])
             for transition in lifecycle["transitions"]}
    diagram = read_repo_text(root, "docs/architecture/diagrams/D09.mmd")
    expected_edges = {(left.upper(), right.upper()) for left, right in re.findall(
        r"(?m)^\s+(\w+) --> (\w+)", diagram)}
    _require(len(edges) == len(lifecycle["transitions"]), "duplicate lifecycle transition")
    _require(edges == expected_edges, "lifecycle/diagram edge mismatch")
    for transition in lifecycle["transitions"]:
        _require(transition["deadline"].startswith("OPEN"),
                 "lifecycle deadline is not open")
        _require(all(transition[key] for key in ("owner", "preconditions", "failure")),
                 "incomplete lifecycle transition")
    deployment = reference["deployment_policy_model"]
    _require({item["kind"] for item in deployment["classes"]} == {
        "WHOLE_IMAGE", "MULTI_IMAGE", "ISOLATED_MODULE", "DATA_UNIT",
        "VENDOR_SERVICE_REPLACEMENT"}, "deployment class set mismatch")
    _require(deployment["identity_stages"] == [
        "INTENDED", "CONFIGURED", "BUILT", "DEPLOYED", "OBSERVED"],
        "deployment identity stages mismatch")
    _require(all(item["owner"].startswith("OPEN") for item in deployment["classes"]),
             "deployment owner is not open")

    # Check proposed first-slice static graph; not actual resolved build or permission grant.
    graph = first_slice["graph"]
    component_ids = {component["id"] for component in catalog["components"]}
    graph_counts = check_graph(graph, component_ids)
    _require(graph["resources"][0]["phase_owners"] == source["resources"][0]["owners"],
             "first-slice resource owners differ from source manifest")
    for mutation in ("cycle", "duplicate_resource", "missing_unit_member"):
        invalid = copy.deepcopy(graph)
        if mutation == "cycle":
            invalid["startup_edges"].append(["execution", "native"])
        elif mutation == "duplicate_resource":
            invalid["resources"].append(invalid["resources"][0])
        else:
            invalid["deployment_units"][0]["members"].pop()
        _must_reject(lambda invalid=invalid: check_graph(invalid, component_ids),
                     "invalid first-slice graph accepted: " + mutation)

    # Prove the check rejects missing/duplicate allocations and inconsistent interfaces.
    for mutation in ("missing", "duplicate", "interface", "missing_review"):
        invalid = copy.deepcopy(catalog)
        if mutation == "missing":
            invalid["components"][0]["requirements"].pop()
        elif mutation == "duplicate":
            invalid["components"][1]["requirements"].append(
                invalid["components"][0]["requirements"][0])
        elif mutation == "interface":
            invalid["components"][0]["interfaces"].append("UNKNOWN_INTERFACE")
        else:
            invalid["components"][0]["design_review"].pop()
        _must_reject(lambda invalid=invalid: check(
            invalid, interface_catalog, canonical, allocation, root),
            "invalid architecture accepted: " + mutation)

    return {
        "status": "PASS",
        "baseline": realization_baseline,
        "root": str(root),
        "counts": {
            "primary_allocations": allocation_count,
            "responsibility_areas": component_count,
            "interface_families": interface_count,
            "selection_rules": len(rules),
            "configuration_analyses": len(reference["configuration_analysis"]),
            "first_slice_graph": graph_counts,
        },
        "negative_checks": 7,
        "semantic_approval": False,
        "product_admission": "NOT_ASSERTED",
    }


def main(root=ROOT):
    try:
        result = validate(root)
    except (ValueError, OSError, KeyError, TypeError, csv.Error,
            subprocess.CalledProcessError) as error:
        print(f"FAIL: realization validation: {error}", file=sys.stderr)
        return 1
    counts = result["counts"]
    print(f"PASS: {counts['primary_allocations']} primary allocations, "
          f"{counts['responsibility_areas']} responsibility areas, "
          f"{counts['interface_families']} interface families; individual review records, "
          "predicate coverage, tri-state examples, conditional timing and proposed graph "
          "checks; negative checks passed. Not semantic approval.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
