"""Read-only portfolio evidence reconciliation for supplied benign reference records.

No equipment operation, physical measurement, acquisition, or acceptance.
"""
import re
from evidence_io import loads
from resource_headroom import digest, uint
from verification_categories import exact, require, text

CLASSES = ("AUTOMOTIVE_MCU", "RESOURCE_CONSTRAINED_MCU", "HETEROGENEOUS_SOC")
PROTOCOLS = ("CAN", "CAN_FD", "LIN")
MAX_BYTES = 2 * 1024 * 1024


def label(value):
    return text(value) and value == value.strip()


def sha(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def collection(value, maximum, what):
    require(isinstance(value, list) and len(value) <= maximum, "invalid " + what)
    return value


def reference(value):
    return value is None or label(value)


def audit(plan, raw):
    exact(plan, ("schema", "status", "revision", "application_sha256", "core_sha256",
                 "portfolio_sha256", "eligible_additional_isa", "limitations"), "plan")
    require(type(plan["schema"]) is int and plan["schema"] == 1
            and plan["status"] == "CANDIDATE_NOT_ACCEPTED"
            and isinstance(plan["revision"], str)
            and re.fullmatch(r"[0-9a-f]{40}", plan["revision"])
            and all(sha(plan[k]) for k in ("application_sha256", "core_sha256", "portfolio_sha256")),
            "invalid portfolio identity")
    require(reference(plan["eligible_additional_isa"]), "invalid ISA declaration")
    require(isinstance(plan["limitations"], list) and 0 < len(plan["limitations"]) <= 64
            and all(label(x) for x in plan["limitations"]), "missing limitations")
    require(isinstance(raw, bytes) and 0 < len(raw) <= MAX_BYTES
            and digest(raw) == plan["portfolio_sha256"], "snapshot mismatch")
    doc = loads(raw.decode("utf-8"))
    exact(doc, ("schema", "revision", "targets", "peers", "topologies", "kits", "channels"), "portfolio")
    require(type(doc["schema"]) is int and doc["schema"] == 1
            and doc["revision"] == plan["revision"], "portfolio revision mismatch")
    findings = []

    def finding(req, reason, item=None):
        findings.append(dict(requirement=req, reason=reason, item=item))

    targets = {}
    observed = set()
    for row in collection(doc["targets"], 128, "targets"):
        exact(row, ("id", "class", "vendor", "isa", "medium", "physical_identity",
                    "manifest_sha256", "application_sha256", "core_sha256",
                    "source_diff_scope", "engineering_minutes", "flash_bytes", "ram_bytes",
                    "no_host_ref", "report_ref", "independent_review_ref", "limitations"), "target")
        tid = row["id"]
        require(label(tid) and tid not in targets and row["class"] in CLASSES
                and all(label(row[k]) for k in ("vendor", "isa", "source_diff_scope"))
                and row["medium"] in ("PHYSICAL", "SIMULATION"), "invalid target")
        require(all(sha(row[k]) for k in ("manifest_sha256", "application_sha256", "core_sha256")),
                "invalid target artifact identity")
        require(all(row[k] is None or uint(row[k]) for k in
                    ("engineering_minutes", "flash_bytes", "ram_bytes")), "invalid resource observation")
        require(all(reference(row[k]) for k in ("physical_identity","no_host_ref","report_ref",
                                                 "independent_review_ref")), "invalid target reference")
        require(isinstance(row["limitations"], list) and 0 < len(row["limitations"]) <= 64
                and all(label(x) for x in row["limitations"]), "missing target limitations")
        if row["medium"] == "SIMULATION":
            require(row["physical_identity"] is None, "simulation claims physical identity")
        else:
            require(label(row["physical_identity"]) and row["physical_identity"] not in observed,
                    "missing or duplicate declared physical identity")
            observed.add(row["physical_identity"])
        matches = (row["application_sha256"] == plan["application_sha256"]
                   and row["core_sha256"] == plan["core_sha256"]
                   and row["source_diff_scope"] == "TARGET_BSP_PROVIDER_ONLY")
        if not matches:
            finding("PL-006", "COMMON_SOURCE_OR_DIFF_SCOPE_MISMATCH", tid)
        standalone = row["class"] != "HETEROGENEOUS_SOC"
        complete = (row["medium"] == "PHYSICAL" and matches
                    and all(row[k] is not None for k in
                            ("engineering_minutes","flash_bytes","ram_bytes","report_ref","independent_review_ref"))
                    and (not standalone or row["no_host_ref"] is not None))
        targets[tid] = (row, complete)
        if not complete:
            finding("ADOPT-001", "PHYSICAL_TARGET_EVIDENCE_INCOMPLETE", tid)

    vendors = sorted({row["vendor"] for row, complete in targets.values()
                      if complete and row["class"] != "HETEROGENEOUS_SOC"})
    classes = sorted({row["class"] for row, complete in targets.values() if complete})
    isas = sorted({row["isa"] for row, complete in targets.values() if complete})
    if len(vendors) < 2:
        finding("PL-006", "TWO_DECLARED_PHYSICAL_MCU_VENDORS_MISSING")
    if plan["eligible_additional_isa"] is None or plan["eligible_additional_isa"] not in isas:
        finding("PL-006", "ADDITIONAL_ISA_EVIDENCE_OR_ELIGIBILITY_OPEN")
    for kind in CLASSES:
        if kind not in classes:
            finding("ADOPT-001", "TARGET_CLASS_OPEN", kind)

    peer_ids, peer_protocols = set(), set()
    for row in collection(doc["peers"], 512, "peers"):
        exact(row, ("id", "target", "protocol", "medium", "fixture_ref", "report_ref",
                    "independent_review_ref", "status"), "peer")
        require(label(row["id"]) and row["id"] not in peer_ids
                and label(row["target"]) and row["target"] in targets
                and row["protocol"] in PROTOCOLS and row["medium"] in ("PHYSICAL","SIMULATION")
                and row["status"] in ("DECLARED_MATCH","FAILED","UNAVAILABLE")
                and all(reference(row[k]) for k in ("fixture_ref","report_ref","independent_review_ref")),
                "invalid peer record")
        peer_ids.add(row["id"])
        target, complete = targets[row["target"]]
        require(row["medium"] == target["medium"], "peer/target medium mismatch")
        if row["status"] == "UNAVAILABLE":
            require(row["report_ref"] is None, "unavailable peer asserts report")
        if (complete and row["status"] == "DECLARED_MATCH"
                and all(row[k] is not None for k in ("fixture_ref","report_ref","independent_review_ref"))):
            peer_protocols.add(row["protocol"])
        else:
            finding("ADOPT-022", "PEER_EVIDENCE_OPEN", row["id"])
    for protocol in PROTOCOLS:
        if protocol not in peer_protocols:
            finding("ADOPT-022", "PHYSICAL_PROTOCOL_OPEN", protocol)

    topology_ids, topology_candidates = set(), []
    for row in collection(doc["topologies"], 64, "topologies"):
        exact(row, ("id", "kind", "controllers", "equivalent_behavior_ref", "failure_report_ref",
                    "independent_review_ref"), "topology")
        require(label(row["id"]) and row["id"] not in topology_ids
                and row["kind"] in ("HYBRID","ZONAL")
                and all(reference(row[k]) for k in ("equivalent_behavior_ref","failure_report_ref",
                                                     "independent_review_ref")), "invalid topology")
        topology_ids.add(row["id"])
        members, domains = set(), set()
        for member in collection(row["controllers"], 128, "controllers"):
            exact(member, ("target","failure_domain"), "controller")
            tid = member["target"]
            require(label(tid) and tid in targets and tid not in members
                    and label(member["failure_domain"]), "invalid or duplicate controller")
            members.add(tid)
            domains.add(member["failure_domain"])
        if (len(members) >= 4 and len(domains) >= 4
                and all(targets[tid][1] for tid in members)
                and all(row[k] is not None for k in ("equivalent_behavior_ref","failure_report_ref",
                                                     "independent_review_ref"))):
            topology_candidates.append(row["id"])
        else:
            finding("ADOPT-022", "TOPOLOGY_EVIDENCE_OPEN", row["id"])
    if not topology_candidates:
        finding("ADOPT-022", "FOUR_PHYSICAL_CONTROLLER_TOPOLOGY_OPEN")
    if not any(complete and row["class"] != "HETEROGENEOUS_SOC"
               for row, complete in targets.values()):
        finding("ADOPT-022", "STANDALONE_NO_HOST_EVIDENCE_OPEN")

    kits = {}
    for row in collection(doc["kits"], 64, "kits"):
        exact(row, ("id","bom_ref","wiring_ref","manifest_ref","footprint_ref",
                    "effort_ref","reproduction_ref","limitations"), "kit")
        kid = row["id"]
        require(label(kid) and kid not in kits
                and all(reference(row[k]) for k in ("bom_ref","wiring_ref","manifest_ref","footprint_ref",
                                                     "effort_ref","reproduction_ref"))
                and isinstance(row["limitations"], list) and 0 < len(row["limitations"]) <= 64
                and all(label(x) for x in row["limitations"]), "invalid kit record")
        complete = all(row[k] is not None for k in ("bom_ref","wiring_ref","manifest_ref","footprint_ref",
                                                     "effort_ref","reproduction_ref"))
        kits[kid] = complete
        if not complete:
            finding("ADOPT-045", "KIT_REPRODUCTION_EVIDENCE_OPEN", kid)
    channels, physical, simulated, unresolved, reproduced = set(), [], [], [], set()
    for row in collection(doc["channels"], 4096, "channels"):
        exact(row, ("id","kit","target","contract_sha256","interface","medium","fixture_ref",
                    "observation_ref","independent_reproduction_ref","status"), "channel")
        cid = row["id"]
        require(label(cid) and cid not in channels and label(row["kit"]) and row["kit"] in kits
                and label(row["target"]) and row["target"] in targets and sha(row["contract_sha256"])
                and label(row["interface"]) and row["medium"] in ("PHYSICAL","SIMULATION")
                and row["status"] in ("DECLARED_MATCH","FAILED","UNAVAILABLE")
                and all(reference(row[k]) for k in ("fixture_ref","observation_ref",
                                                     "independent_reproduction_ref")), "invalid channel")
        channels.add(cid)
        target, complete = targets[row["target"]]
        require(row["medium"] == target["medium"], "channel/target medium mismatch")
        if row["status"] == "UNAVAILABLE":
            require(row["observation_ref"] is None, "unavailable channel asserts observation")
        recorded = (row["status"] == "DECLARED_MATCH" and kits[row["kit"]]
                    and all(row[k] is not None for k in ("fixture_ref","observation_ref",
                                                         "independent_reproduction_ref")))
        if recorded and row["medium"] == "PHYSICAL" and complete:
            physical.append(cid)
            reproduced.add(cid)
        elif recorded and row["medium"] == "SIMULATION":
            simulated.append(cid)
            reproduced.add(cid)
        else:
            unresolved.append(cid)
            finding("ADOPT-045", "CHANNEL_EVIDENCE_OPEN", cid)
    if len(reproduced) < 50:
        finding("ADOPT-045", "FIFTY_REPRODUCED_CONFIGURED_CONTRACTS_OPEN")
    return {"schema": 1, "status": "PHYSICAL_PORTFOLIO_NOT_ACCEPTED",
            "revision": plan["revision"], "declared_physical_mcu_vendors": vendors,
            "declared_physical_classes": classes, "declared_physical_isas": isas,
            "declared_physical_peer_protocols": sorted(peer_protocols),
            "declared_topology_candidates": sorted(topology_candidates),
            "configured_channels": len(channels), "declared_physical_channels": sorted(physical),
            "declared_simulated_channels": sorted(simulated), "unresolved_channels": sorted(unresolved),
            "open_findings": findings, "actual_physical_validation_verified": False,
            "actual_artifact_identity_verified": False, "independent_review_verified": False,
            "approval_asserted": False, "release_authorized": False}
