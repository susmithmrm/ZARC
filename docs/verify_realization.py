# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Check proposed architecture allocation, not semantic or product acceptance."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCH = ROOT / "docs/architecture"
REAL = ROOT / "docs/realization"


def load_csv(path, key):
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert all(None not in r and None not in r.values() for r in rows), path
    result = {r[key]: r for r in rows}
    assert len(result) == len(rows), path
    return result


def check(catalog, interface_catalog, canonical, allocation):
    assert set(canonical) == set(allocation)
    components = {c["id"]: c for c in catalog["components"]}
    interfaces = {i["id"]: i for i in interface_catalog["interfaces"]}
    assert len(components) == len(catalog["components"])
    assert len(interfaces) == len(interface_catalog["interfaces"])
    owners = {}
    for cid, c in components.items():
        assert c["requirements"] and c["candidate_paths"] and c["interfaces"]
        assert c["responsibility"] and c["placement"] and c["verification_design"]
        assert c["status"] == "PROPOSED_FOR_REVIEW"
        assert len(c["interfaces"]) == len(set(c["interfaces"]))
        for path in c["candidate_paths"]:
            assert (ROOT / path).is_file(), path
        for iid in c["interfaces"]:
            assert iid in interfaces and cid in interfaces[iid]["participants"], (cid, iid)
        review = {r["requirement"]: r for r in c["design_review"]}
        assert len(review) == len(c["design_review"])
        assert set(review) == set(c["requirements"]), cid
        for item in review.values():
            assert item["realization"].strip()
            assert item["disposition"] == "OPEN_REVIEW_AND_EVIDENCE"
            assert item["scope_proposal"] in (
                "CONFIGURATION", "PORTFOLIO", "RELEASE", "PROGRAM",
                "CONFIGURATION_AND_PROGRAM", "SELECTED_SCOPE_REQUIRES_APPROVAL")
        for rid in c["requirements"]:
            assert rid in canonical and rid not in owners, rid
            owners[rid] = cid
            a, z = allocation[rid], canonical[rid]
            vr = review[rid]["verification_reference"]
            assert (vr["id"], vr["method"], vr["gate"]) == (z["Verification_ID"], z["Method"], z["Gate"]), rid
            assert vr["status"] == "NOT RUN" and vr["acceptance_source"], rid
            assert a["Implementation unit"] == f"{cid} — {c['name']}", rid
            assert a["Host-based verification work product"] == c["verification_design"], rid
            assert (a["Design"], a["Responsible role"], a["Acceptance condition"], a["Verification ID"]) == (
                z["Design_ref"], z["Owner"], z["Acceptance"], z["Verification_ID"]), rid
    assert set(owners) == set(canonical), "unallocated requirement"
    for iid, i in interfaces.items():
        assert all(i[k] for k in ("name", "authority", "data", "execution", "failure", "verification", "version"))
        assert len(i["participants"]) >= 2 and len(i["participants"]) == len(set(i["participants"]))
        for cid in i["participants"]:
            assert cid in components and iid in components[cid]["interfaces"], (iid, cid)
    return len(owners), len(components), len(interfaces)


def main():
    import copy
    manifest = json.loads((ARCH / "BASELINE.json").read_text(encoding="utf-8"))
    catalog = json.loads((REAL / "component-catalog.json").read_text(encoding="utf-8"))
    interfaces = json.loads((REAL / "interface-catalog.json").read_text(encoding="utf-8"))
    assert catalog["baseline"] == manifest["baseline"]
    assert catalog["status"] == interfaces["status"] == "PROPOSED_FOR_REVIEW"
    canonical = load_csv(ARCH / "12-Requirements-Verification.csv", "ID")
    allocation = load_csv(ARCH / "realization/17-Development-Allocation.csv", "Requirement")
    assert len(canonical) == manifest["requirements"]
    result = check(catalog, interfaces, canonical, allocation)
    # Verify derived predicate coverage and conditional timing arithmetic without accepting any target.
    selection = json.loads((REAL / "selection-model.json").read_text(encoding="utf-8"))
    rules = {r["expression"]: r for r in selection["rules"]}
    assert selection["baseline"] == manifest["baseline"]
    assert selection["status"] == "DESIGN_PROPOSAL_NOT_ADMISSION"
    assert len(rules) == len(selection["rules"])
    assert set(rules) == {r["Profiles"] for r in canonical.values()}
    import re
    dictionary = dict(re.findall(r"(?m)^\| `([^`]+)` \| (.+?) \|$", (ARCH / "09-Verification-Engineering.md").read_text(encoding="utf-8")))
    assert set(dictionary) == set(rules)
    required_portfolio = {"ZARC-" + suffix for suffix in (
        "PL-006", "SUP-015", "SUP-016", "SUP-018", "ADOPT-001", "ADOPT-022",
        "ADOPT-039", "ADOPT-042", "ADOPT-044", "ADOPT-082")}
    assert set(selection["portfolio_nonwaivable"]) == required_portfolio
    reviewed = {x["requirement"]: x for c in catalog["components"] for x in c["design_review"]}
    assert {rid for rid, review in reviewed.items() if review["portfolio_nonwaivable"]} == required_portfolio
    assert all(review["scope_resolution"].startswith("OPEN") for review in reviewed.values())
    for rule in rules.values():
        assert rule["frozen_interpretation"] == dictionary[rule["expression"]]
        assert rule["review_status"] == "OPEN"
        assert rule["fact_provenance"]
        assert all(d["require"] in rules and d["when"] for d in rule["conditional_dependencies"])
        assert rule["operator"] in ("FACT", "AND", "OR", "ASSIGNED_SCOPE")
        assert rule["inputs"]
        assert all(p in rules and p != rule["expression"] for p in rule["prerequisites"])
    # Reject cycles in declared prerequisite relationships.
    def visit(key, ancestry):
        assert key not in ancestry, key
        for dep in rules[key]["prerequisites"] + [d["require"] for d in rules[key]["conditional_dependencies"]]:
            visit(dep, ancestry | {key})
    for key in rules:
        visit(key, set())
    ref = json.loads((REAL / "reference-design.json").read_text(encoding="utf-8"))
    assert ref["status"] == "DESIGN_PROPOSAL_NOT_ADMISSION"
    assert ref["baseline"] == manifest["baseline"]
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    from timing_analysis import analyze
    expected = {p.relative_to(ROOT).as_posix() for p in (ROOT / "config/targets").glob("native-sim-*.json")}
    assert {x["manifest"] for x in ref["configuration_analysis"]} == expected
    for target in ref["configuration_analysis"]:
        source = json.loads((ROOT / target["manifest"]).read_text(encoding="utf-8"))
        assert source["tasks"] == target["declared_tasks"]
        assert source["budgets"] == target["declared_budgets"]
        assert target["admission"] == "BLOCKED_UNPROVEN_ASSUMPTIONS"
        conditional = analyze(source["tasks"], uniprocessor=True, fully_preemptive=True, no_self_suspension=True)
        for item in target["conditional_results"]:
            actual = conditional[item["name"]]
            assert actual["response_us"] == item["conditional_response_us"]
            assert actual["deadline_us"] == item["deadline_us"]
            assert actual["admitted"] == item["conditional_converged"]
            assert item["conditional_margin_us"] == actual["deadline_us"] - actual["response_us"]
        try:
            analyze(source["tasks"], uniprocessor=True, fully_preemptive=True, no_self_suspension=False)
        except ValueError:
            pass
        else:
            raise AssertionError("unsupported actual suspension accepted")
    slice_ = ref["first_slice"]
    assert slice_["status"] == "DESIGN_PROPOSAL_NOT_ADMISSION"
    source = json.loads((ROOT / slice_["source_manifest"]).read_text(encoding="utf-8"))
    assert slice_["endpoint"] == source["benign_runtime"]
    families = {x["id"] for x in interfaces["interfaces"]}
    ports = slice_["ports"]
    assert len({p["id"] for p in ports}) == len(ports)
    for port in ports:
        assert port["family"] in families and port["max_pending"] > 0
        assert port["approval"] == "OPEN" and port["limit_kind"]
        assert port["deadline_ms"] is None or port["deadline_ms"] > 0
        assert all(port[k] for k in ("producer", "consumer", "kind", "fields", "overflow", "initial", "test"))
    # Evaluate illustrative tri-state expression semantics; no actual applicability verdict.
    def evaluate(rule, facts):
        values = [facts.get(k) for k in rule["inputs"]]
        assert all(value is True or value is False or value is None for value in values)
        if rule["operator"] == "AND":
            return False if False in values else True if all(x is True for x in values) else None
        if rule["operator"] == "OR":
            return True if True in values else False if all(x is False for x in values) else None
        if rule["operator"] == "ASSIGNED_SCOPE":
            return True if values[0] is True else None
        return values[0]

    def blockers(facts):
        verdicts = {key: evaluate(rule, facts) for key, rule in rules.items()}
        failures = set()
        for key, rule in rules.items():
            if verdicts[key] is not True:
                continue
            for dep in rule["prerequisites"]:
                if verdicts[dep] is not True:
                    failures.add((key, dep))
            for fact in rule["conditional_facts"]:
                if facts.get(fact) is not True:
                    failures.add((key, fact))
            for item in rule["conditional_dependencies"]:
                trigger = facts.get(item["when"])
                if trigger is None or (trigger is True and verdicts[item["require"]] is not True):
                    failures.add((key, item["require"]))
        return failures

    assert evaluate(rules["SELECTED:EDGE_AI_OR_EXTERNAL_AI"], {}) is None
    assert evaluate(rules["SELECTED:EDGE_AI_OR_EXTERNAL_AI"],
                    {"capability.EDGE_AI": False, "capability.EXTERNAL_AI": True}) is True
    assert evaluate(rules["SELECTED:EDGE_AI_OR_EXTERNAL_AI"],
                    {"capability.EDGE_AI": False}) is None
    assert evaluate(rules["SELECTED:ZONE"], {"profile.Z": True}) is True
    assert evaluate(rules["C:UART"], {"profile.C": True}) is None
    assert ("SELECTED:BROKER", "SELECTED:HOST") in blockers({"capability.BROKER": True})
    assert ("SELECTED:COORDINATED_UPDATE", "SELECTED:UPDATE") in blockers(
        {"capability.COORDINATED_UPDATE": True, "capability.UPDATE": False})
    assert evaluate(rules["ALL"], {}) is None
    assert evaluate(rules["ALL"], {"approved_requirement_scope_assignment": False}) is None
    assert evaluate(rules["G1-C-LAB"], {"profile.C": True, "approved_reference_scope.G1-C-LAB": True,
                    "approved_reference_scope.physical_bench": False, "resolved_bindings.uart_admitted": False}) is False
    assert ("SELECTED:TSN", "SELECTED:TIME_SYNC") in blockers({"capability.TSN": True, "capability.ETHERNET": True})
    assert ("SELECTED:TSN", "SELECTED:TIME_SYNC") not in blockers({"capability.TSN": True, "capability.ETHERNET": True,
                    "approved_tsn.schedule_requires_time_sync": False})
    assert ("SELECTED:SCORE", "SELECTED:HOST") in blockers({"capability.SCORE": True})
    assert ("SELECTED:CYCLIC_SIGNALS", "approved_signal_transport.applicable") in blockers({"capability.CYCLIC_SIGNALS": True})

    assert ref["implementation_order"] == ["companion", "edge", "zonal", "integrated"]
    profiles = ref["profile_realization"]
    assert [p["profile"] for p in profiles] == ref["implementation_order"]
    for profile in profiles:
        candidate = json.loads((ROOT / profile["manifest"]).read_text(encoding="utf-8"))
        assert candidate["profile"] == profile["profile"]
        runtime = candidate.get("profile_runtime") or candidate["benign_runtime"]
        endpoints = runtime.get("endpoint_ids") or [runtime["endpoint_id"]]
        assert profile["endpoint_ids"] == endpoints
        assert set(profile["local_ports"]) == {port["id"] for port in ports}
        assert set(profile["selected_design_families"]) <= families
        assert all(profile[k] for k in ("interaction", "dependencies", "unresolved", "verification"))
    cross_ports = {p["id"]: p for p in ref["cross_profile_ports"]}
    assert len(cross_ports) == len(ref["cross_profile_ports"])
    for port in cross_ports.values():
        assert port["family"] in families and port["status"] == "OPEN_REVIEW_AND_ALLOCATION"
        assert port["bounds"].startswith("OPEN") and port["fields"] and port["failure"]
        assert port["requirements"] and set(port["requirements"]) <= set(canonical)
    for profile in profiles:
        assert set(profile["cross_profile_ports"] + profile["optional_cross_profile_ports"]) <= set(cross_ports)
        assert not set(profile["cross_profile_ports"]) & set(profile["optional_cross_profile_ports"])
        assert profile["local_port_instantiation"] and profile["profile_contract_status"].startswith("OPEN")
        if profile["profile"] == "edge":
            assert not profile["cross_profile_ports"]
    for finding in ref["retained_source_review"]:
        assert finding["status"] == "OPEN" and finding["direction"] and finding["finding"]
        assert set(finding["requirements"]) <= set(canonical)
        assert all((ROOT / p).is_file() for p in finding["files"])
    companion = json.loads((REAL / "companion-admission.json").read_text(encoding="utf-8"))
    assert companion["baseline"] == manifest["baseline"] and companion["status"] == "NOT_ADMITTED"
    candidate = json.loads((ROOT / companion["manifest"]).read_text(encoding="utf-8"))
    assert candidate["profile"] == "companion"
    for key, value in companion["declared"].items():
        assert candidate[key] == value, key
    # Pin the reviewed source observations; update and re-review when source changes.
    import hashlib
    evidence = {e["id"]: e for e in companion["evidence"]}
    assert len(evidence) == len(companion["evidence"])
    for e in evidence.values():
        raw = (ROOT / e["path"]).read_bytes()
        digest = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\x00" + raw).hexdigest()
        assert digest == e["git_blob_sha"], "reviewed source changed: " + e["path"]
        assert e["anchor"] in raw.decode("utf-8"), e["id"]
    facts = {f["key"]: f["value"] for f in companion["selection"]["facts"]}
    assert len(facts) == len(companion["selection"]["facts"])
    assert all(type(value) is bool for value in facts.values())
    assert all(set(f["evidence"]) <= set(evidence) and f["evidence"] for f in companion["selection"]["facts"])
    assert set(facts) <= {key for rule in rules.values() for key in rule["inputs"]}
    observations = {r["expression"]: r["candidate_value"] for r in companion["selection"]["observations"]}
    assert len(observations) == len(companion["selection"]["observations"]) == len(rules)
    assert observations == {key: evaluate(rule, facts) for key, rule in rules.items()}
    assert observations["ALL"] is None and observations["G1-C-LAB"] is False
    assert observations["SELECTED:BROKER"] is None and observations["SELECTED:TRANSPORT"] is None
    assert all(x["allocation"] == "OPEN" and set(x["evidence"]) <= set(evidence) for x in companion["actual_contexts"])
    assert all(q["slots"] > 0 and q["evidence"] in evidence for q in companion["queues"])
    assert {q["name"]: q["slots"] for q in companion["queues"]} == {
        "commands": 2, "replies": 2, "lab_queue": 2, "zarc_observations": 4}
    proposed = companion["proposed"]
    deps = {n["id"]: n["requires"] for n in proposed["service_dependencies"]}
    assert len(deps) == len(proposed["service_dependencies"])
    def walk(node, ancestry):
        assert node in deps and node not in ancestry
        for child in deps[node]:
            walk(child, ancestry | {node})
    for node in deps:
        walk(node, set())
    def closure(node):
        return {node} | set().union(*(closure(x) for x in deps[node]))
    assert not closure("local_authority") & {"remote_session", "lab_link", "guest_policy", "maintenance", "local_catalog"}
    local_ports = {p["id"] for p in ref["first_slice"]["ports"]}
    remote_ports = {p["id"] for p in ref["cross_profile_ports"]}
    assert all(p["family"] in families and set(p["instances"]) <= local_ports | remote_ports
               and p["capacity"] and p["failure"] for p in proposed["ports"])
    assert all(not b["approved"] and b["method"] and b["owner"] for b in proposed["budgets"])
    assert {g["id"] for g in companion["gates"]} == {"A01", "A02", "A03", "A04", "A05", "A06", "A07"}
    assert all(g["status"] in ("OPEN", "BLOCKED") and g["exit"] for g in companion["gates"])
    assert all(c["status"] == "NOT RUN" and set(c["requirements"]) <= set(canonical)
               and c["plan"] and c["review"] for c in companion["verification_plan"])
    assert len({c["id"] for c in companion["verification_plan"]}) == len(companion["verification_plan"])
    lifecycle = ref["lifecycle_model"]
    edges = {(t["from"], t["to"]) for t in lifecycle["transitions"]}
    diagram = (ARCH / "diagrams/D09.mmd").read_text(encoding="utf-8")
    expected_edges = {(a.upper(), b.upper()) for a, b in re.findall(r"(?m)^\s+(\w+) --> (\w+)", diagram)}
    assert len(edges) == len(lifecycle["transitions"])
    assert edges == expected_edges, (edges, expected_edges)
    for transition in lifecycle["transitions"]:
        assert transition["deadline"].startswith("OPEN")
        assert all(transition[k] for k in ("owner", "preconditions", "failure"))
    deployment = ref["deployment_policy_model"]
    assert {x["kind"] for x in deployment["classes"]} == {
        "WHOLE_IMAGE", "MULTI_IMAGE", "ISOLATED_MODULE", "DATA_UNIT", "VENDOR_SERVICE_REPLACEMENT"}
    assert deployment["identity_stages"] == ["INTENDED", "CONFIGURED", "BUILT", "DEPLOYED", "OBSERVED"]
    assert all(x["owner"].startswith("OPEN") for x in deployment["classes"])

    # Check proposed first-slice static graph; not actual resolved build or permission grant.
    def graph_check(graph):
        nodes = {n["id"]: n for n in graph["nodes"]}
        assert len(nodes) == len(graph["nodes"])
        assert all(n["component"] in {c["id"] for c in catalog["components"]} for n in nodes.values())
        assert graph["status"] == "PROPOSED_MINIMUM_CORE_NOT_RESOLVED_BUILD"
        dependencies = {key: [] for key in nodes}
        for owner, prerequisite in graph["startup_edges"]:
            assert owner in nodes and prerequisite in nodes
            assert prerequisite not in dependencies[owner]
            dependencies[owner].append(prerequisite)
        def visit_node(node, ancestry):
            assert node not in ancestry, node
            for prerequisite in dependencies[node]:
                visit_node(prerequisite, ancestry | {node})
        for node in nodes:
            visit_node(node, set())
        resource_ids = set()
        for resource in graph["resources"]:
            assert resource["id"] not in resource_ids
            resource_ids.add(resource["id"])
            assert set(resource["phase_owners"]) == {"reset", "boot", "run", "maintenance", "shutdown"}
            assert all(isinstance(x, str) and x for x in resource["phase_owners"].values())
            assert resource["run_authority"] in nodes and resource["device_executor"] in nodes
        allocated = [member for unit in graph["deployment_units"] for member in unit["members"]]
        assert len(allocated) == len(set(allocated)) and set(allocated) == set(nodes)
        assert all(unit["replacement_policy"].startswith("OPEN") for unit in graph["deployment_units"])
        assert graph["unresolved_actual_features"]

    graph = slice_["graph"]
    graph_check(graph)
    assert graph["resources"][0]["phase_owners"] == source["resources"][0]["owners"]
    for mutation in ("cycle", "duplicate_resource", "missing_unit_member"):
        invalid = copy.deepcopy(graph)
        if mutation == "cycle":
            invalid["startup_edges"].append(["execution", "native"])
        elif mutation == "duplicate_resource":
            invalid["resources"].append(invalid["resources"][0])
        else:
            invalid["deployment_units"][0]["members"].pop()
        try:
            graph_check(invalid)
        except AssertionError:
            pass
        else:
            raise AssertionError("invalid first-slice graph accepted: " + mutation)

    # Prove the check rejects missing/duplicate allocations and inconsistent interfaces.
    for mutation in ("missing", "duplicate", "interface", "missing_review"):
        invalid = copy.deepcopy(catalog)
        if mutation == "missing":
            invalid["components"][0]["requirements"].pop()
        elif mutation == "duplicate":
            invalid["components"][1]["requirements"].append(invalid["components"][0]["requirements"][0])
        elif mutation == "interface":
            invalid["components"][0]["interfaces"].append("UNKNOWN_INTERFACE")
        else:
            invalid["components"][0]["design_review"].pop()
        try:
            check(invalid, interfaces, canonical, allocation)
        except AssertionError:
            pass
        else:
            raise AssertionError("invalid architecture accepted: " + mutation)
    print(f"PASS: {result[0]} primary allocations, {result[1]} responsibility areas, {result[2]} interface families; individual review records, predicate coverage, tri-state examples, conditional timing and proposed graph checks; negative checks passed. Not semantic approval.")


if __name__ == "__main__":
    main()
