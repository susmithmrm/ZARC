"""Candidate supplier admission checks. Acceptance requires independent review."""
import argparse
from pathlib import Path
import re

from evidence_io import load

def validate_api_lifecycle(policy):
    """Validate an explicitly declared exact-version compatibility policy.

    This checks the declaration and upgrade decisions supplied by the product
    owner. It does not infer semantic compatibility from version strings.
    """
    if not isinstance(policy,dict) or set(policy)!={
            "supported_versions","deprecated_versions","compatible_upgrades"}:
        raise ValueError("invalid API lifecycle policy fields")
    supported=policy["supported_versions"]
    deprecated=policy["deprecated_versions"]
    upgrades=policy["compatible_upgrades"]
    def version_list(values,name):
        if (not isinstance(values,list) or
                any(not isinstance(v,str) or not v.strip() for v in values) or
                len(set(values))!=len(values)):
            raise ValueError("invalid "+name)
    version_list(supported,"supported API versions")
    version_list(deprecated,"deprecated API versions")
    if not supported or not set(deprecated)<=set(supported):
        raise ValueError("deprecated versions must be supported versions")
    if not isinstance(upgrades,list):
        raise ValueError("invalid compatible upgrades")
    seen=set()
    for pair in upgrades:
        if (not isinstance(pair,list) or len(pair)!=2 or
                any(not isinstance(v,str) or not v.strip() for v in pair)):
            raise ValueError("invalid compatible upgrade pair")
        source,target=pair
        if source not in supported or target not in supported:
            raise ValueError("compatible upgrade references unsupported version")
        if source==target or target in deprecated:
            raise ValueError("compatible upgrade has invalid target")
        key=(source,target)
        if key in seen:
            raise ValueError("duplicate compatible upgrade")
        seen.add(key)
    return True

def upgrade_is_compatible(policy,source_version,target_version):
    """Return whether the exact declared upgrade fixture is supported."""
    validate_api_lifecycle(policy)
    if (not isinstance(source_version,str) or not isinstance(target_version,str) or
            not source_version.strip() or not target_version.strip()):
        return False
    return [source_version,target_version] in policy["compatible_upgrades"]

def validate(record):
    errors=[]
    if not isinstance(record,dict):
        return ["record must be an object"]
    for name in ("supplier","component","version","maintainer","support_policy","change_policy","license",
                 "api_contract","resource_budget","limitations","evidence_reference"):
        if not isinstance(record.get(name),str) or not record[name].strip():
            errors.append("missing "+name)
    try:
        validate_api_lifecycle(record.get("api_lifecycle"))
    except ValueError as exc:
        errors.append(str(exc))
    if not re.fullmatch(r"[0-9a-f]{40}",str(record.get("revision",""))):
        errors.append("immutable source revision required")
    if record.get("status")!="CANDIDATE":
        errors.append("this tool does not authorize supported or qualified status")
    dependencies=record.get("dependencies")
    if not isinstance(dependencies,list):
        errors.append("dependency list required")
    else:
        seen=set()
        for item in dependencies:
            if not isinstance(item,dict):
                errors.append("invalid dependency")
                continue
            name=item.get("name")
            if not isinstance(name,str) or not name.strip():
                errors.append("missing or duplicate dependency name")
            else:
                name=name.strip()
                if name in seen:
                    errors.append("missing or duplicate dependency name")
                else:
                    seen.add(name)
            for key in ("version","license","review_reference"):
                if not isinstance(item.get(key),str) or not item[key].strip():
                    errors.append("dependency missing "+key)
    return errors


MIGRATION_STAGES = ("inventory", "import_review", "isolated_build", "equivalence",
                    "fallback_exercise", "accountable_review")
MIGRATION_INPUTS = ("DBC", "LDF", "ARXML")
MIGRATION_STOP = frozenset({"missing_evidence", "behavior_mismatch", "peer_regression",
                            "unavailable_fallback", "scope_change"})

def validate_migration_plan(plan):
    """ADOPT-044: validate an offline, non-admitted benign migration plan.

    References are declarations, not verified evidence. No import, deployment,
    actuator access, rollback execution or approval is performed.
    """
    def require(ok, message):
        if not ok:
            raise ValueError(message)
    def exact(value, fields, label):
        require(isinstance(value, dict) and set(value) == set(fields),
                "invalid " + label + " fields")
    def text(value):
        return isinstance(value, str) and bool(value.strip())
    def revision(value):
        return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{40}", value) is not None
    exact(plan, ("schema", "status", "scope", "original", "candidate", "inputs",
                 "stages", "stop_conditions", "fallback"), "migration plan")
    require(type(plan["schema"]) is int and plan["schema"] == 1, "invalid schema")
    require(plan["status"] == "CANDIDATE_NOT_ADMITTED", "migration cannot assert admission")
    require(text(plan["scope"]), "missing benign scope")
    for key in ("original", "candidate"):
        row = plan[key]
        exact(row, ("revision", "configuration", "application", "peer_contract"), key)
        require(revision(row["revision"]) and all(text(row[k]) for k in
                ("configuration", "application", "peer_contract")), "invalid deployment identity")
    original, candidate = plan["original"], plan["candidate"]
    require(original != candidate, "distinct candidate deployment required")
    require(original["application"] == candidate["application"] and
            original["peer_contract"] == candidate["peer_contract"],
            "migration must retain declared application and peer contract")
    inputs = plan["inputs"]
    require(isinstance(inputs, list) and len(inputs) == len(MIGRATION_INPUTS), "input inventory")
    seen, missing = set(), []
    for row in inputs:
        exact(row, ("format", "state", "reference", "sha256", "disposition"), "input")
        fmt = row["format"]
        require(isinstance(fmt, str) and fmt in MIGRATION_INPUTS and fmt not in seen,
                "unexpected or duplicate input format")
        seen.add(fmt)
        require(text(row["disposition"]), "missing input disposition")
        if row["state"] == "DECLARED_AUTHORIZED":
            require(text(row["reference"]) and isinstance(row["sha256"], str) and
                    re.fullmatch(r"[0-9a-f]{64}", row["sha256"]) is not None,
                    "declared authorized input requires reference and digest")
        else:
            require(row["state"] == "OPEN" and row["reference"] is None and
                    row["sha256"] is None, "unavailable input must remain OPEN")
            missing.append(fmt)
    stages = plan["stages"]
    require(isinstance(stages, list) and len(stages) == len(MIGRATION_STAGES), "stage inventory")
    for name, row in zip(MIGRATION_STAGES, stages):
        exact(row, ("name", "state", "expected", "evidence_required"), "stage")
        require(row["name"] == name and row["state"] == "PLANNED" and
                text(row["expected"]) and text(row["evidence_required"]),
                "stage must be ordered, planned and evidence-scoped")
    stops = plan["stop_conditions"]
    require(isinstance(stops, list) and all(isinstance(s, str) for s in stops) and
            len(stops) == len(MIGRATION_STOP) and set(stops) == MIGRATION_STOP,
            "incomplete stop conditions")
    fallback = plan["fallback"]
    exact(fallback, ("revision", "configuration", "procedure_ref", "verification_required"), "fallback")
    require(fallback["revision"] == original["revision"] and
            fallback["configuration"] == original["configuration"] and
            text(fallback["procedure_ref"]) and text(fallback["verification_required"]),
            "fallback must identify the original deployment and required verification")
    return {"status": "MIGRATION_PLAN_VALIDATED_NOT_ACCEPTED",
            "requirement": "ZARC-ADOPT-044", "missing_inputs": sorted(missing),
            "approval_asserted": False, "execution_asserted": False,
            "remaining_evidence": ["lawful input and tool review", "independent integrator",
                                   "equivalent behavior and unchanged peer evidence",
                                   "measured effort and exercised fallback"]}


def validate_roadmap_review(record):
    """SUP-015: check candidate public comparison structure, not equivalence."""
    from datetime import date
    from urllib.parse import urlsplit
    def require(ok, message):
        if not ok:
            raise ValueError(message)
    def exact(value, fields, label):
        require(isinstance(value, dict) and set(value) == set(fields),
                "invalid " + label + " fields")
    def text(value):
        return isinstance(value, str) and bool(value.strip())
    def day(value):
        require(isinstance(value, str), "date must be a string")
        result = date.fromisoformat(value)
        require(result.isoformat() == value, "date must be YYYY-MM-DD")
        return result
    exact(record, ("schema", "status", "review_date", "owner", "cadence",
                   "confidential_roadmaps", "comparisons"), "review")
    require(type(record["schema"]) is int and record["schema"] == 1, "invalid schema")
    require(record["status"] == "CANDIDATE_NOT_ACCEPTED", "review cannot assert acceptance")
    reviewed = day(record["review_date"])
    require(text(record["owner"]), "missing owner")
    require(record["cadence"] == ["QUARTERLY", "ANNUAL", "BEFORE_MAJOR_CHANGE"],
            "review cadence must be complete")
    require(record["confidential_roadmaps"] == "UNAVAILABLE", "confidential inputs remain unavailable")
    rows = record["comparisons"]
    require(isinstance(rows, list) and bool(rows), "missing comparisons")
    seen, groups = set(), set()
    for row in rows:
        exact(row, ("id", "category", "source", "version", "access_date", "owner",
                    "trace", "status", "evidence", "migration_limits", "disposition"), "comparison")
        require(text(row["id"]) and row["id"] not in seen, "duplicate comparison")
        seen.add(row["id"])
        require(row["category"] in ("AUTOSAR_CLASSIC", "ALTERNATIVE", "INDUSTRY_DIRECTION"),
                "unknown comparison category")
        groups.add(row["category"])
        require(text(row["source"]), "missing public source")
        url = urlsplit(row["source"])
        require(url.scheme == "https" and bool(url.hostname) and
                url.username is None and url.password is None, "invalid public source URL")
        require(day(row["access_date"]) <= reviewed, "source accessed after review date")
        require(all(text(row[k]) for k in ("version", "owner", "evidence",
                    "migration_limits", "disposition")), "incomplete comparison")
        require(row["status"] in ("OPEN", "PARTIAL", "NOT_APPLICABLE"),
                "equivalence requires separate accountable evidence")
        trace = row["trace"]
        require(isinstance(trace, list) and bool(trace) and all(
            isinstance(rid, str) and re.fullmatch(r"ZARC-[A-Z]+-[0-9]{3}", rid)
            for rid in trace) and len(set(trace)) == len(trace), "invalid requirement trace")
        require("ZARC-SUP-015" in trace, "missing SUP-015 trace")
    require(groups == {"AUTOSAR_CLASSIC", "ALTERNATIVE", "INDUSTRY_DIRECTION"},
            "missing comparison category")
    return {"status": "ROADMAP_REVIEW_VALIDATED_NOT_ACCEPTED",
            "requirement": "ZARC-SUP-015", "comparisons": len(rows),
            "approval_asserted": False, "equivalence_asserted": False,
            "confidential_roadmaps": "UNAVAILABLE"}


# Offline, fixed-shape advisory contract fixture. This is not a runtime model
# loader, inference provider, authenticated approval or physical-control path.
def validate_advisory_artifact(metadata, artifact, expected):
    """ADOPT-056: match exact declared fixture contract and supplied bytes."""
    from hashlib import sha256
    fields = {"provider", "model", "revision", "digest", "schema", "preprocessing",
              "runtime", "precision", "operation", "shape", "unit", "source",
              "timebase"}
    def valid(row):
        return (isinstance(row, dict) and set(row) == fields
                and all(isinstance(row[k], str) and bool(row[k].strip())
                        for k in fields - {"revision", "shape"})
                and type(row["revision"]) is int and row["revision"] > 0
                and re.fullmatch(r"[0-9a-f]{64}", row["digest"]) is not None
                and type(row["shape"]) is list and len(row["shape"]) == 1
                and type(row["shape"][0]) is int and row["shape"][0] == 2
                and row["operation"] == "READ_ONLY_ADVISORY"
                and row["precision"] == "int32")
    if (not valid(metadata) or not valid(expected) or metadata != expected
            or not isinstance(artifact, bytes) or not 1 <= len(artifact) <= 4096
            or sha256(artifact).hexdigest() != metadata["digest"]):
        raise ValueError("invalid or mismatched advisory artifact")
    return dict(metadata, shape=list(metadata["shape"]))


def evaluate_advisory_fixture(metadata, artifact, expected, policy, sample, advice):
    """ADOPT-058/059: validate benign declared input/output without inference.

    Policy values are synthetic allocations; caller supplies the one monotonic
    timebase and current provider epoch. No identity authenticity is inferred.
    Unusable input or advice yields no value and cannot convey physical state.
    """
    contract = validate_advisory_artifact(metadata, artifact, expected)
    def uint(value):
        return type(value) is int and 0 <= value <= (1 << 64) - 1
    fields = {"now", "epoch", "max_age", "min_value", "max_value",
              "min_confidence", "max_validity"}
    if (not isinstance(policy, dict) or set(policy) != fields
            or not all(uint(policy[k]) for k in fields - {"min_value", "max_value"})
            or not all(type(policy[k]) is int and -(1 << 31) <= policy[k] < (1 << 31)
                       for k in ("min_value", "max_value"))
            or not policy["epoch"] or not policy["max_validity"]
            or policy["min_value"] > policy["max_value"]
            or policy["min_confidence"] > 1000):
        raise ValueError("invalid advisory fixture allocation")
    def result(state, value=None):
        return {"status": state, "advisory_value": value,
                "physical_state_confirmed": False, "authority_granted": False,
                "approval_asserted": False}
    now, epoch = policy["now"], policy["epoch"]
    sample_fields = {"source", "sequence", "tick", "timebase", "unit",
                     "preprocessing", "quality", "values", "epoch", "job"}
    if not isinstance(sample, dict) or set(sample) != sample_fields:
        return result("INPUT_INVALID")
    if (not all(uint(sample[k]) for k in ("sequence", "tick", "epoch", "job"))
            or not sample["sequence"] or not sample["job"]
            or sample["epoch"] != epoch or sample["tick"] > now
            or any(sample[k] != contract[k] for k in
                   ("source", "timebase", "unit", "preprocessing"))
            or sample["quality"] != "VALID"
            or not isinstance(sample["values"], list) or len(sample["values"]) != 2
            or not all(type(v) is int and policy["min_value"] <= v <= policy["max_value"]
                       for v in sample["values"])):
        return result("INPUT_INVALID")
    if now - sample["tick"] > policy["max_age"]:
        return result("INPUT_STALE")
    advice_fields = {"identity", "epoch", "job", "input_sequence", "produced",
                     "valid_from", "valid_until", "confidence_permille", "kind", "value"}
    if not isinstance(advice, dict) or set(advice) != advice_fields:
        return result("ADVICE_UNAVAILABLE")
    numeric = {"epoch", "job", "input_sequence", "produced", "valid_from",
               "valid_until", "confidence_permille"}
    if (advice["identity"] != contract or not all(uint(advice[k]) for k in numeric)
            or advice["epoch"] != epoch or advice["job"] != sample["job"]
            or advice["input_sequence"] != sample["sequence"]
            or not sample["tick"] <= advice["produced"] <= advice["valid_from"] <= advice["valid_until"]
            or advice["valid_until"] - advice["valid_from"] > policy["max_validity"]
            or advice["confidence_permille"] > 1000
            or advice["kind"] != "ADVISORY_ONLY"
            or type(advice["value"]) is not int
            or not policy["min_value"] <= advice["value"] <= policy["max_value"]):
        return result("ADVICE_INVALID")
    if not advice["valid_from"] <= now <= advice["valid_until"]:
        return result("ADVICE_EXPIRED_OR_NOT_YET_VALID")
    if advice["confidence_permille"] < policy["min_confidence"]:
        return result("ADVICE_LOW_CONFIDENCE")
    return result("CANDIDATE_ADVICE_ONLY", advice["value"])


def validate_advisory_change(previous, candidate, evaluation, review):
    """ADOPT-068: check exact evaluated revision and declared review reference.

    This cannot authorize deployment or independently verify evaluation/review.
    An unevaluated or mismatched revision is rejected, even if review is named.
    """
    from hashlib import sha256
    from evidence_io import dumps
    def identity(row):
        return (isinstance(row, dict) and set(row) == {"model", "revision", "digest"}
                and isinstance(row["model"], str) and bool(row["model"].strip())
                and type(row["revision"]) is int and row["revision"] > 0
                and isinstance(row["digest"], str)
                and re.fullmatch(r"[0-9a-f]{64}", row["digest"]) is not None)
    if (not identity(previous) or not identity(candidate)
            or previous["model"] != candidate["model"]
            or candidate["revision"] <= previous["revision"]
            or candidate["digest"] == previous["digest"]):
        raise ValueError("invalid model change identity")
    if (not isinstance(evaluation, dict)
            or set(evaluation) != {"identity", "result", "evidence_ref"}
            or evaluation["identity"] != candidate
            or evaluation["result"] != "DECLARED_EVALUATED"
            or not isinstance(evaluation["evidence_ref"], str)
            or not evaluation["evidence_ref"].strip()):
        raise ValueError("unevaluated or mismatched candidate model")
    evaluation_digest = sha256(dumps(evaluation, sort_keys=True).encode("utf-8")).hexdigest()
    if (not isinstance(review, dict)
            or set(review) != {"identity", "evaluation_digest", "review_ref", "disposition"}
            or review["identity"] != candidate
            or review["evaluation_digest"] != evaluation_digest
            or not isinstance(review["review_ref"], str) or not review["review_ref"].strip()
            or review["disposition"] != "DECLARED_REVIEW_FOR_ADMISSION"):
        raise ValueError("missing or mismatched candidate change review")
    return {"status": "MODEL_CHANGE_RECORD_VALIDATED_NOT_ADMITTED",
            "evaluation_digest": evaluation_digest, "approval_asserted": False,
            "deployment_authorized": False, "online_learning_authorized": False}


def evaluate_rollout_fixture(plan, observations):
    """ADOPT-028/HOST-015: offline cohort decision, never an update operation.

    Exact-version compatibility is explicitly supplied for each dependency.
    An unavailable, failed, interrupted or recovered observation pauses the
    entire synthetic cohort. Unknown installed state is never inferred.
    """
    def require(ok, message):
        if not ok:
            raise ValueError(message)
    def exact(value, fields, label):
        require(isinstance(value, dict) and set(value) == set(fields),
                "invalid " + label + " fields")
    def ident(value):
        return isinstance(value, str) and 0 < len(value) <= 64 and re.fullmatch(
            r"[A-Za-z0-9_.-]+", value) is not None
    exact(plan, ("schema", "status", "nodes", "dependencies", "stop_policy"), "rollout")
    require(type(plan["schema"]) is int and plan["schema"] == 1, "invalid rollout schema")
    require(plan["status"] == "CANDIDATE_NOT_ADMITTED" and
            plan["stop_policy"] == "PAUSE_ON_ANY_UNCERTAINTY", "invalid rollout policy")
    require(isinstance(plan["nodes"], list) and 1 <= len(plan["nodes"]) <= 16,
            "invalid cohort size")
    nodes = {}
    for row in plan["nodes"]:
        exact(row, ("id", "original", "target"), "node")
        require(all(ident(row[k]) for k in row) and row["id"] not in nodes
                and row["original"] != row["target"], "invalid node allocation")
        nodes[row["id"]] = row
    edges = {}
    require(isinstance(plan["dependencies"], list) and len(plan["dependencies"]) <= 64,
            "invalid dependency count")
    for row in plan["dependencies"]:
        exact(row, ("dependent", "prerequisite", "compatible_pairs"), "dependency")
        a, b = row["dependent"], row["prerequisite"]
        require(ident(a) and ident(b) and a in nodes and b in nodes and a != b
                and (a, b) not in edges, "invalid dependency identity")
        pairs = row["compatible_pairs"]
        require(isinstance(pairs, list) and 1 <= len(pairs) <= 4, "invalid compatibility set")
        checked = set()
        for pair in pairs:
            require(isinstance(pair, list) and len(pair) == 2 and
                    all(ident(v) for v in pair) and
                    pair[0] in (nodes[a]["original"], nodes[a]["target"]) and
                    pair[1] in (nodes[b]["original"], nodes[b]["target"]) and
                    tuple(pair) not in checked, "invalid compatibility pair")
            checked.add(tuple(pair))
        require((nodes[a]["original"], nodes[b]["original"]) in checked and
                (nodes[a]["target"], nodes[b]["target"]) in checked,
                "original and target dependency sets must be declared compatible")
        edges[a, b] = checked
    order = []
    remaining = set(nodes)
    while remaining:
        ready = sorted(n for n in remaining if
                       all(b in order for a, b in edges if a == n))
        require(bool(ready), "cyclic rollout dependencies")
        order.extend(ready)
        remaining.difference_update(ready)
    require(isinstance(observations, list) and len(observations) == len(nodes),
            "complete observation inventory required")
    observed = {}
    blocking = []
    states = {"PLANNED", "STAGED", "INSTALLED", "UNAVAILABLE", "FAILED",
              "INTERRUPTED", "RECOVERED"}
    for row in observations:
        exact(row, ("id", "state", "observed_version", "health"), "observation")
        n, state, version, health = row["id"], row["state"], row["observed_version"], row["health"]
        require(ident(n) and n in nodes and n not in observed and
                isinstance(state, str) and state in states, "invalid observation identity")
        require(version is None or (ident(version) and
                version in (nodes[n]["original"], nodes[n]["target"])), "unsupported observed version")
        require(health in ("HEALTHY", "FAILED", "UNKNOWN"), "invalid health")
        expected = {"PLANNED": nodes[n]["original"], "STAGED": nodes[n]["original"],
                    "INSTALLED": nodes[n]["target"], "RECOVERED": nodes[n]["original"]}
        if state in expected:
            require(version == expected[state] and health == "HEALTHY",
                    "state contradicts observed version or health")
        if state == "UNAVAILABLE":
            require(version is None and health == "UNKNOWN", "unavailable node must not invent state")
        if state in ("FAILED", "INTERRUPTED"):
            require(health != "HEALTHY", "failed or interrupted node cannot be healthy")
        if state in ("UNAVAILABLE", "FAILED", "INTERRUPTED", "RECOVERED"):
            blocking.append(n + ":" + state)
        observed[n] = dict(row)
    versions = {n: row["observed_version"] for n, row in observed.items()}
    for (a, b), pairs in sorted(edges.items()):
        if (versions[a], versions[b]) not in pairs:
            blocking.append(a + ":" + b + ":UNKNOWN_OR_INCOMPATIBLE")
    eligible = []
    if not blocking:
        for n in order:
            if observed[n]["state"] != "STAGED":
                continue
            if any(observed[b]["state"] != "INSTALLED" for a, b in edges if a == n):
                continue
            hypothetical = dict(versions, **{n: nodes[n]["target"]})
            if all((hypothetical[a], hypothetical[b]) in pairs for (a, b), pairs in edges.items()):
                eligible.append(n)
        if not eligible and not all(row["state"] == "INSTALLED" for row in observed.values()):
            # Planned nodes may still need staging. A staged but blocked cohort
            # is explicitly paused rather than inventing a compatible order.
            if any(row["state"] == "STAGED" for row in observed.values()):
                blocking.append("NO_COMPATIBLE_STAGED_ACTIVATION")
    return {"status": "PAUSED" if blocking else "COMPLETE_OBSERVED" if all(
                row["state"] == "INSTALLED" for row in observed.values()) else "CANDIDATE_PLAN",
            "dependency_order": order, "eligible_for_review": [] if blocking else eligible,
            "blocking": sorted(blocking), "observations": [observed[n] for n in sorted(observed)],
            "deployment_authorized": False, "approval_asserted": False}


def evaluate_model_recovery_fixture(record):
    """ADOPT-062: offline review of explicit interrupted activation observations."""
    def require(ok, message):
        if not ok:
            raise ValueError(message)
    def digest(value):
        return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None
    def identity(row):
        return (isinstance(row, dict) and set(row) == {"model", "revision", "digest", "firmwares"}
                and isinstance(row["model"], str) and bool(row["model"].strip())
                and type(row["revision"]) is int and row["revision"] > 0 and digest(row["digest"])
                and isinstance(row["firmwares"], list) and 1 <= len(row["firmwares"]) <= 16
                and all(digest(v) for v in row["firmwares"])
                and len(set(row["firmwares"])) == len(row["firmwares"]))
    require(isinstance(record, dict) and set(record) == {"status", "firmware", "last_accepted",
            "candidate", "observed_digest", "activation", "fallback_policy"}, "invalid recovery record")
    require(record["status"] == "CANDIDATE_NOT_ADMITTED" and digest(record["firmware"])
            and record["fallback_policy"] == "EXACT_LAST_ACCEPTED_OR_DISABLED",
            "invalid recovery allocation")
    prior, candidate = record["last_accepted"], record["candidate"]
    require(identity(candidate) and (prior is None or identity(prior)), "invalid model identities")
    if prior is not None:
        require(prior["model"] == candidate["model"] and prior["revision"] < candidate["revision"]
                and prior["digest"] != candidate["digest"], "invalid model revision progression")
    require(record["activation"] in ("INTERRUPTED", "RESTARTED_UNCONFIRMED", "FAILED"),
            "fixture restricted to incomplete activation")
    observed = record["observed_digest"]
    require(observed is None or digest(observed), "invalid observed model digest")
    selection = None
    if prior is not None and record["firmware"] in prior["firmwares"]:
        selection = prior["digest"]
    return {"status": "FALLBACK_CANDIDATE_FOR_REVIEW" if selection else "DISABLED_CANDIDATE_FOR_REVIEW",
            "proposed_digest": selection, "observed_digest": observed,
            "observed_state_matches_proposal": bool(selection and observed == selection),
            "deployment_authorized": False, "approval_asserted": False,
            "actual_recovery_asserted": False}


def _contract_require(ok, message):
    if not ok:
        raise ValueError(message)


def _contract_fields(row, keys, label):
    _contract_require(isinstance(row, dict) and set(row) == set(keys),
                      "invalid " + label + " fields")


def _contract_uint(value, minimum=0, maximum=(1 << 64) - 1):
    return type(value) is int and minimum <= value <= maximum


def _contract_id(value):
    return isinstance(value, str) and 0 < len(value) <= 64 and re.fullmatch(
        r"[A-Za-z0-9_-]+", value) is not None


def _contract_digest(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def evaluate_storage_shutdown_fixture(plan, observation):
    """SVC-027: offline budget/disposition, not a shutdown or write operation."""
    _contract_fields(plan, ("status", "min_hold_ticks", "reserved_ticks",
                            "max_write_ticks", "max_bytes", "fallback"), "storage plan")
    _contract_require(plan["status"] == "CANDIDATE_NOT_ADMITTED" and
                      plan["fallback"] == "RETAIN_LAST_VERIFIED_OR_UNKNOWN" and
                      all(_contract_uint(plan[k], 1 if k != "reserved_ticks" else 0)
                          for k in ("min_hold_ticks", "reserved_ticks", "max_write_ticks", "max_bytes")) and
                      plan["reserved_ticks"] + plan["max_write_ticks"] <= plan["min_hold_ticks"],
                      "contradictory declared hold-up budget")
    _contract_fields(observation, ("notification_tick", "now", "requested_bytes",
                                   "declared_write_ticks", "last_verified_digest"), "storage observation")
    now, notice = observation["now"], observation["notification_tick"]
    _contract_require(_contract_uint(now) and (notice is None or _contract_uint(notice)) and
                      _contract_uint(observation["requested_bytes"], 1) and
                      _contract_uint(observation["declared_write_ticks"], 1) and
                      (observation["last_verified_digest"] is None or
                       _contract_digest(observation["last_verified_digest"])), "invalid storage observation")
    remaining = None if notice is None or notice > now else max(0, plan["min_hold_ticks"] -
                                                                (now - notice) - plan["reserved_ticks"])
    fits = (remaining is not None and observation["requested_bytes"] <= plan["max_bytes"]
            and observation["declared_write_ticks"] <= min(remaining, plan["max_write_ticks"]))
    return {"status": "BOUNDED_WORK_CANDIDATE_FOR_REVIEW" if fits else "RECOVERY_ONLY",
            "remaining_declared_ticks": remaining,
            "fallback_digest": observation["last_verified_digest"],
            "fallback_state": "DECLARED_LAST_VERIFIED" if observation["last_verified_digest"] else "UNKNOWN",
            "write_authorized": False, "actual_recovery_asserted": False,
            "hold_up_measured": False, "approval_asserted": False}


def validate_factory_unit_fixture(plan, record, prior_serials):
    """ADOPT-009: nonsecret synthetic manufacturing trace record."""
    _contract_fields(plan, ("status", "product", "firmware", "configuration",
                            "mandatory_tests", "retention_ticks"), "factory plan")
    _contract_require(plan["status"] == "CANDIDATE_NOT_ADMITTED" and
                      _contract_id(plan["product"]) and _contract_digest(plan["firmware"]) and
                      _contract_digest(plan["configuration"]) and _contract_uint(plan["retention_ticks"], 1),
                      "invalid factory allocation")
    tests = plan["mandatory_tests"]
    _contract_require(isinstance(tests, dict) and 1 <= len(tests) <= 32 and
                      all(_contract_id(k) and _contract_uint(v, 1) for k, v in tests.items()),
                      "invalid mandatory test inventory")
    _contract_require(isinstance(prior_serials, list) and len(prior_serials) <= 4096 and
                      all(_contract_id(s) for s in prior_serials) and
                      len(set(prior_serials)) == len(prior_serials), "invalid prior serial inventory")
    _contract_fields(record, ("serial", "product", "firmware", "configuration",
                              "created_tick", "results"), "unit record")
    _contract_require(_contract_id(record["serial"]) and record["serial"] not in prior_serials and
                      record["product"] == plan["product"] and record["firmware"] == plan["firmware"] and
                      record["configuration"] == plan["configuration"] and
                      _contract_uint(record["created_tick"]) and
                      record["created_tick"] + plan["retention_ticks"] <= (1 << 64) - 1,
                      "duplicate serial or mismatched unit identity")
    _contract_require(isinstance(record["results"], list) and len(record["results"]) <= len(tests),
                      "invalid result inventory")
    results = {}
    for row in record["results"]:
        _contract_fields(row, ("test", "revision", "verdict", "evidence_digest"), "factory test result")
        key = row["test"]
        _contract_require(_contract_id(key) and key in tests and key not in results and
                          _contract_uint(row["revision"], 1) and row["revision"] == tests[key] and
                          row["verdict"] in ("PASS", "FAIL", "NOT_RUN") and
                          ((row["verdict"] == "NOT_RUN" and row["evidence_digest"] is None) or
                           (row["verdict"] != "NOT_RUN" and _contract_digest(row["evidence_digest"]))),
                          "invalid factory result identity")
        results[key] = row["verdict"]
    incomplete = sorted(k for k in tests if results.get(k) != "PASS")
    return {"status": "FACTORY_RECORD_CHECKED_NOT_ACCEPTED", "serial": record["serial"],
            "incomplete_or_failed": incomplete, "declared_tests_complete": not incomplete,
            "retention_until_tick": record["created_tick"] + plan["retention_ticks"],
            "actual_factory_test_asserted": False, "approval_asserted": False}


def replay_export_fixture(policy, events):
    """HOST-014/ADOPT-029: bounded offline synthetic export replay.

    No private or sensitive data collection, actual host connection, retention
    enforcement outside the fixture, legal approval or installed-state inference.
    """
    _contract_fields(policy, ("status", "owner", "purpose", "reader", "controllers", "fields",
                              "capacity", "max_age", "retention_ticks"), "export policy")
    _contract_require(policy["status"] == "CANDIDATE_NOT_ADMITTED" and
                      all(_contract_id(policy[k]) for k in ("owner", "purpose", "reader")) and
                      _contract_uint(policy["capacity"], 1, 16) and
                      _contract_uint(policy["max_age"]) and _contract_uint(policy["retention_ticks"], 1),
                      "invalid export allocation")
    controllers, allowed = policy["controllers"], policy["fields"]
    _contract_require(isinstance(controllers, list) and 1 <= len(controllers) <= 16 and
                      all(_contract_id(v) for v in controllers) and len(set(controllers)) == len(controllers) and
                      isinstance(allowed, list) and 1 <= len(allowed) <= 8 and
                      all(v in ("fixture_indicator", "fixture_sample", "fixture_counter") for v in allowed) and
                      len(set(allowed)) == len(allowed), "unsupported or duplicate export scope")
    _contract_require(isinstance(events, list) and len(events) <= 128, "invalid export replay length")
    buffer, outcomes, last = [], [], {}
    previous_tick, expired = 0, 0
    for event in events:
        _contract_fields(event, ("kind", "tick", "reader", "purpose", "report"), "export event")
        now, kind = event["tick"], event["kind"]
        _contract_require(_contract_uint(now, previous_tick) and kind in ("OFFER", "READ", "TICK", "DELETE"),
                          "invalid export event order")
        previous_tick = now
        kept = [row for row in buffer if now - row["sample_tick"] < policy["retention_ticks"]]
        expired += len(buffer) - len(kept)
        buffer = kept
        if kind == "OFFER":
            _contract_require(event["reader"] is None and event["purpose"] is None,
                              "offer has unexpected reader or purpose")
            report = event["report"]
            _contract_fields(report, ("controller", "field", "epoch", "sequence", "sample_tick",
                                      "quality", "value", "installed", "configuration"), "export report")
            controller, field = report["controller"], report["field"]
            if controller not in controllers or field not in allowed:
                status = "OUT_OF_SCOPE"
            else:
                _contract_require(_contract_uint(report["epoch"], 1) and _contract_uint(report["sequence"], 1)
                                  and _contract_uint(report["sample_tick"], 0, now) and
                                  report["quality"] in ("VALID", "STALE", "UNAVAILABLE", "UNKNOWN") and
                                  (report["installed"] is None or _contract_digest(report["installed"])) and
                                  (report["configuration"] is None or _contract_digest(report["configuration"])),
                                  "invalid export report identity")
                _contract_require((report["quality"] == "VALID" and type(report["value"]) is int and
                                   -(1 << 31) <= report["value"] < (1 << 31)) or
                                  (report["quality"] != "VALID" and report["value"] is None),
                                  "invalid export value or quality")
                key = (controller, field)
                identity = (report["epoch"], report["sequence"])
                if key in last and identity <= last[key]:
                    status = "DELAYED_OR_DUPLICATE"
                else:
                    if key in last and identity[0] > last[key][0]:
                        buffer = [r for r in buffer if (r["controller"], r["field"]) != key]
                    last[key] = identity
                    if now - report["sample_tick"] >= policy["retention_ticks"]:
                        status = "EXPIRED"
                    elif len(buffer) >= policy["capacity"]:
                        status = "CAPACITY_DROP_NEW"
                    else:
                        buffer.append(dict(report))
                        status = "RETAINED"
        elif kind == "TICK":
            _contract_require(event["report"] is None and event["reader"] is None and
                              event["purpose"] is None, "invalid tick event")
            status = "EXPIRY_CHECKED"
        else:
            _contract_require(event["report"] is None, "invalid export operation")
            authorized = event["reader"] == policy["reader"] and event["purpose"] == policy["purpose"]
            if not authorized:
                status = "OUT_OF_SCOPE"
            elif kind == "DELETE":
                buffer.clear()
                status = "DELETED_FIXTURE_BUFFER"
            elif not buffer:
                status = "UNAVAILABLE"
            else:
                row = buffer.pop(0)
                quality = row["quality"]
                if quality == "VALID" and now - row["sample_tick"] > policy["max_age"]:
                    quality = "STALE"
                outcomes.append({"tick": now, "status": "SYNTHETIC_EXPORT",
                                 "report": {**row, "quality": quality,
                                            "value": row["value"] if quality == "VALID" else None}})
                continue
        outcomes.append({"tick": now, "status": status})
    return {"status": "EXPORT_FIXTURE_NOT_ACCEPTED", "outcomes": outcomes,
            "retained_count": len(buffer), "expired_count": expired,
            "actual_export_asserted": False, "privacy_approval_asserted": False,
            "installed_state_inferred": False, "approval_asserted": False}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("submission",type=Path)
    modes=p.add_mutually_exclusive_group()
    modes.add_argument("--migration-plan", action="store_true", help="validate offline ADOPT-044 planning record")
    modes.add_argument("--roadmap-review", action="store_true", help="validate offline SUP-015 comparison record")
    a=p.parse_args()
    if a.migration_plan:
        import json
        print(json.dumps(validate_migration_plan(load(a.submission)), sort_keys=True))
        return 0
    if a.roadmap_review:
        import json
        print(json.dumps(validate_roadmap_review(load(a.submission)), sort_keys=True))
        return 0
    errors=validate(load(a.submission))
    if errors:
        print("\n".join(errors))
        return 1
    print("Candidate submission structurally complete; independent acceptance still required")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
