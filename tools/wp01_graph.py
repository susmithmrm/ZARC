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


def _fixture_fields(row, keys, label):
    if not isinstance(row, dict) or set(row) != set(keys):
        raise ValueError("invalid " + label + " fields")


def _fixture_id(value):
    return isinstance(value, str) and 0 < len(value) <= 64 and all(
        c.isascii() and (c.isalnum() or c in "_-") for c in value)


def _fixture_uint(value, minimum=0, maximum=(1 << 64) - 1):
    return type(value) is int and minimum <= value <= maximum


def _fixture_require(ok, message):
    if not ok:
        raise ValueError(message)


def evaluate_owner_observations(plan, reports, now):
    """SYS-015: compare declared peer observations; never grant or transfer authority."""
    _fixture_fields(plan, ("status", "members", "boot_epochs", "generation",
                          "max_age", "fallback"), "ownership plan")
    _fixture_require(plan["status"] == "CANDIDATE_NOT_ADMITTED" and
                     plan["fallback"] == "NON_ACTUATING_UNKNOWN", "invalid ownership scope")
    members = plan["members"]
    _fixture_require(isinstance(members, list) and len(members) == 2 and
                     all(_fixture_id(m) for m in members) and len(set(members)) == 2,
                     "exactly two declared members required")
    boots = plan["boot_epochs"]
    _fixture_require(isinstance(boots, dict) and set(boots) == set(members) and
                     all(_fixture_uint(v, 1) for v in boots.values()) and
                     _fixture_uint(plan["generation"], 1) and
                     _fixture_uint(plan["max_age"]) and _fixture_uint(now), "invalid observation allocation")
    _fixture_require(isinstance(reports, list) and len(reports) <= 2, "invalid report count")
    observed = {}
    for row in reports:
        _fixture_fields(row, ("member", "boot_epoch", "generation", "tick",
                             "quality", "synchronized", "observed_owner"), "owner report")
        member = row["member"]
        _fixture_require(_fixture_id(member) and member in members and member not in observed and
                         all(_fixture_uint(row[k], 1 if k != "tick" else 0)
                             for k in ("boot_epoch", "generation", "tick")) and
                         row["quality"] in ("VALID", "UNKNOWN", "STALE", "UNAVAILABLE") and
                         type(row["synchronized"]) is bool and
                         (row["observed_owner"] is None or row["observed_owner"] in members),
                         "invalid owner report")
        observed[member] = row
    usable = [row for member, row in observed.items()
              if row["boot_epoch"] == boots[member] and row["generation"] == plan["generation"]
              and row["quality"] == "VALID" and row["synchronized"]
              and row["tick"] <= now and now - row["tick"] <= plan["max_age"]]
    owner = None
    if len(usable) == 2 and usable[0]["observed_owner"] == usable[1]["observed_owner"]:
        owner = usable[0]["observed_owner"]
    return {"status": "CONSISTENT_OWNER_OBSERVED" if owner else "NON_ACTUATING_UNKNOWN",
            "observed_owner": owner, "usable_reports": len(usable),
            "authority_granted": False, "failover_executed": False, "approval_asserted": False}


def validate_processor_fixture(record):
    """NET-003: validate synthetic processor/image/resource declarations, not a SoC."""
    _fixture_fields(record, ("status", "domains", "regions", "dependencies", "observed"),
                    "processor fixture")
    _fixture_require(record["status"] == "CANDIDATE_NOT_ADMITTED", "invalid processor scope")
    def image_digest(value):
        return isinstance(value, str) and len(value) == 64 and all(c in "0123456789abcdef" for c in value)
    domains = {}
    _fixture_require(isinstance(record["domains"], list) and 1 <= len(record["domains"]) <= 8,
                     "invalid domain inventory")
    for row in record["domains"]:
        _fixture_fields(row, ("id", "image"), "domain")
        _fixture_require(_fixture_id(row["id"]) and row["id"] not in domains and
                         image_digest(row["image"]), "invalid domain identity")
        domains[row["id"]] = row["image"]
    regions = []
    ids = set()
    _fixture_require(isinstance(record["regions"], list) and 1 <= len(record["regions"]) <= 32,
                     "invalid memory inventory")
    for row in record["regions"]:
        _fixture_fields(row, ("id", "owner", "start", "size", "kind", "initializer"), "memory region")
        _fixture_require(_fixture_id(row["id"]) and row["id"] not in ids and
                         _fixture_id(row["owner"]) and row["owner"] in domains and
                         row["initializer"] == row["owner"] and
                         _fixture_uint(row["start"]) and _fixture_uint(row["size"], 1) and
                         row["start"] + row["size"] <= 1 << 64 and
                         row["kind"] in ("PRIVATE", "DMA"), "invalid memory or DMA ownership")
        end = row["start"] + row["size"]
        _fixture_require(all(end <= start or previous_end <= row["start"]
                             for start, previous_end in regions), "overlapping memory ownership")
        regions.append((row["start"], end))
        ids.add(row["id"])
    _fixture_require(isinstance(record["dependencies"], list) and len(record["dependencies"]) <= 32,
                     "invalid image dependency inventory")
    edges = set()
    for row in record["dependencies"]:
        _fixture_fields(row, ("dependent", "prerequisite", "required_image"), "image dependency")
        a, b = row["dependent"], row["prerequisite"]
        _fixture_require(_fixture_id(a) and _fixture_id(b) and a in domains and b in domains and
                         a != b and (a, b) not in edges and row["required_image"] == domains[b],
                         "unknown or incompatible image dependency")
        edges.add((a, b))
    order, remaining = [], set(domains)
    while remaining:
        ready = sorted(n for n in remaining if all(b in order for a, b in edges if a == n))
        _fixture_require(bool(ready), "cyclic image dependency")
        order.extend(ready)
        remaining.difference_update(ready)
    observed = {}
    _fixture_require(isinstance(record["observed"], list) and len(record["observed"]) <= len(domains),
                     "invalid observed inventory")
    for row in record["observed"]:
        _fixture_fields(row, ("id", "image", "boot_epoch", "initialized"), "domain observation")
        _fixture_require(_fixture_id(row["id"]) and row["id"] in domains and
                         row["id"] not in observed and
                         (row["image"] is None or image_digest(row["image"])) and
                         _fixture_uint(row["boot_epoch"], 1) and type(row["initialized"]) is bool,
                         "invalid domain observation")
        observed[row["id"]] = row
    unresolved = [n for n in order if n not in observed or observed[n]["image"] != domains[n]
                  or not observed[n]["initialized"]]
    return {"status": "PROCESSOR_DECLARATION_CHECKED_NOT_ADMITTED",
            "startup_order": order, "unresolved": unresolved,
            "declared_set_matches_observations": not unresolved,
            "actual_initialization_asserted": False, "approval_asserted": False}


def evaluate_traffic_boundary(record):
    """ADOPT-023: conservative synthetic traffic arithmetic; raw data stays external."""
    _fixture_fields(record, ("status", "capacity_bytes", "local_reserved_bytes",
                            "window_ticks", "streams"), "traffic fixture")
    _fixture_require(record["status"] == "CANDIDATE_NOT_ADMITTED" and
                     _fixture_uint(record["capacity_bytes"], 1) and
                     _fixture_uint(record["local_reserved_bytes"]) and
                     _fixture_uint(record["window_ticks"], 1), "invalid traffic allocation")
    _fixture_require(isinstance(record["streams"], list) and 1 <= len(record["streams"]) <= 32,
                     "invalid stream inventory")
    ids = set()
    reserved = record["local_reserved_bytes"]
    for row in record["streams"]:
        _fixture_fields(row, ("id", "kind", "destination", "bytes_per_message",
                             "messages_per_window"), "stream")
        _fixture_require(_fixture_id(row["id"]) and row["id"] not in ids and
                         row["kind"] in ("RAW_PERCEPTION", "SUPERVISION") and
                         row["destination"] in ("EXTERNAL", "CONSTRAINED_CONTROLLER") and
                         _fixture_uint(row["bytes_per_message"], 1) and
                         _fixture_uint(row["messages_per_window"]), "invalid stream declaration")
        _fixture_require(row["kind"] != "RAW_PERCEPTION" or row["destination"] == "EXTERNAL",
                         "raw perception must remain external")
        ids.add(row["id"])
        if row["destination"] == "CONSTRAINED_CONTROLLER":
            reserved += row["bytes_per_message"] * row["messages_per_window"]
    return {"status": "TRAFFIC_DECLARATION_CHECKED_NOT_ACCEPTED",
            "reserved_bytes": reserved, "remaining_bytes": record["capacity_bytes"] - reserved,
            "within_declared_budget": reserved <= record["capacity_bytes"],
            "interference_measured": False, "authority_granted": False, "approval_asserted": False}


def validate_signal_mapping(mapping):
    """CON-022/031: exact, read-only synthetic frame mapping, no bus access.

    Bit offsets are LSB0 in an integer formed from the whole declared frame
    using the selected byte order. This is not a DBC/Motorola importer.
    """
    _fixture_fields(mapping, ("status", "id", "revision", "authority", "drop_policy",
                             "frame_id", "length", "byte_order", "bit_offset", "width",
                             "signed", "scale_num", "scale_den", "offset", "invalid_raw",
                             "multiplexer"), "signal mapping")
    _fixture_require(mapping["status"] == "CANDIDATE_NOT_ADMITTED" and
                     _fixture_id(mapping["id"]) and _fixture_uint(mapping["revision"], 1) and
                     mapping["authority"] == "READ_ONLY" and mapping["drop_policy"] == "DROP_NEW",
                     "invalid mapping scope")
    _fixture_require(_fixture_uint(mapping["frame_id"], 0, 2047) and
                     _fixture_uint(mapping["length"], 1, 8) and
                     mapping["byte_order"] in ("little", "big") and
                     _fixture_uint(mapping["bit_offset"], 0, 63) and
                     _fixture_uint(mapping["width"], 1, 32) and
                     mapping["bit_offset"] + mapping["width"] <= 8 * mapping["length"] and
                     type(mapping["signed"]) is bool, "invalid field layout")
    _fixture_require(type(mapping["scale_num"]) is int and
                     0 < abs(mapping["scale_num"]) <= (1 << 31) - 1 and
                     _fixture_uint(mapping["scale_den"], 1, (1 << 31) - 1) and
                     type(mapping["offset"]) is int and -(1 << 31) <= mapping["offset"] < (1 << 31),
                     "invalid rational conversion")
    invalid = mapping["invalid_raw"]
    _fixture_require(isinstance(invalid, list) and len(invalid) <= 16 and
                     all(_fixture_uint(v, 0, (1 << mapping["width"]) - 1) for v in invalid) and
                     len(set(invalid)) == len(invalid), "invalid sentinel set")
    mux = mapping["multiplexer"]
    if mux is not None:
        _fixture_fields(mux, ("bit_offset", "width", "value"), "multiplexer")
        _fixture_require(_fixture_uint(mux["bit_offset"], 0, 63) and
                         _fixture_uint(mux["width"], 1, 8) and
                         mux["bit_offset"] + mux["width"] <= mapping["length"] * 8 and
                         _fixture_uint(mux["value"], 0, (1 << mux["width"]) - 1) and
                         (mux["bit_offset"] + mux["width"] <= mapping["bit_offset"] or
                          mapping["bit_offset"] + mapping["width"] <= mux["bit_offset"]),
                         "invalid or overlapping multiplexer")
    return digest(canonical(mapping))


def decode_signal_fixture(mapping, frame_id, payload, revision):
    """Return exact rational observation or no value; no encoding or sending."""
    from fractions import Fraction
    mapping_digest = validate_signal_mapping(mapping)
    def result(status, value=None):
        return {"status": status, "mapping_sha256": mapping_digest,
                "value": None if value is None else [value.numerator, value.denominator],
                "authority_granted": False}
    if (type(frame_id) is not int or frame_id != mapping["frame_id"] or
            type(revision) is not int or revision != mapping["revision"] or
            not isinstance(payload, bytes) or len(payload) != mapping["length"]):
        return result("MISMATCH")
    word = int.from_bytes(payload, mapping["byte_order"])
    mux = mapping["multiplexer"]
    if mux is not None and (word >> mux["bit_offset"]) & ((1 << mux["width"]) - 1) != mux["value"]:
        return result("UNAVAILABLE")
    raw = (word >> mapping["bit_offset"]) & ((1 << mapping["width"]) - 1)
    if raw in mapping["invalid_raw"]:
        return result("UNAVAILABLE")
    if mapping["signed"] and raw & (1 << (mapping["width"] - 1)):
        raw -= 1 << mapping["width"]
    return result("VALID", Fraction(raw * mapping["scale_num"], mapping["scale_den"]) + mapping["offset"])


def cyclic_observation_quality(policy, sample_tick, receive_tick, now):
    """CON-030: arithmetic on declared fixture timing, never a measured clock."""
    _fixture_fields(policy, ("period", "max_age", "uncertainty", "max_uncertainty"), "cyclic policy")
    _fixture_require(_fixture_uint(policy["period"], 1) and
                     all(_fixture_uint(policy[k]) for k in ("max_age", "uncertainty", "max_uncertainty")) and
                     _fixture_uint(now), "invalid timing allocation")
    if (not _fixture_uint(sample_tick) or not _fixture_uint(receive_tick) or
            not sample_tick <= receive_tick <= now or policy["uncertainty"] > policy["max_uncertainty"]):
        return {"quality": "UNKNOWN", "missed_periods": None, "measurement_asserted": False}
    conservative_age = now - sample_tick + policy["uncertainty"]
    return {"quality": "VALID" if conservative_age <= policy["max_age"] else "STALE",
            "missed_periods": (now - receive_tick) // policy["period"],
            "measurement_asserted": False}


def replay_redundant_observations(mapping, policy, events):
    """NET-010/CON-022: bounded two-path synthetic observation replay.

    One logical source has an explicit generation epoch; independent path
    restarts do not reset its sequence. Duplicates never enqueue a second
    sample. A contradictory same-sequence observation clears the queue and
    invalidates that generation. Nothing here transmits or authorizes commands.
    """
    mapping_digest = validate_signal_mapping(mapping)
    _fixture_fields(policy, ("paths", "capacity", "source_epoch", "timing"), "path policy")
    paths = policy["paths"]
    _fixture_require(isinstance(paths, list) and len(paths) == 2 and
                     all(_fixture_id(p) for p in paths) and len(set(paths)) == 2 and
                     _fixture_uint(policy["capacity"], 1, 16) and
                     _fixture_uint(policy["source_epoch"], 1), "invalid path allocation")
    cyclic_observation_quality(policy["timing"], 0, 0, 0)
    _fixture_require(isinstance(events, list) and len(events) <= 128, "invalid replay size")
    links = {p: {"epoch": 0, "available": False} for p in paths}
    queue, outcomes = [], []
    source_epoch, last_sequence, last_tick = policy["source_epoch"], 0, 0
    last_identity = None
    conflicted = False
    for event in events:
        _fixture_fields(event, ("kind", "tick", "path", "path_epoch", "source_epoch",
                                "sequence", "sample_tick", "frame_id", "revision", "payload"),
                        "path event")
        kind, now, path = event["kind"], event["tick"], event["path"]
        _fixture_require(kind in ("UP", "DOWN", "RESET_SOURCE", "FRAME", "DRAIN") and
                         _fixture_uint(now, last_tick), "invalid event or time order")
        last_tick = now
        # Expired observations are removed before any delivery.
        queue = [r for r in queue if cyclic_observation_quality(
            policy["timing"], r["sample_tick"], r["receive_tick"], now)["quality"] == "VALID"]
        if kind in ("UP", "DOWN"):
            _fixture_require(path in paths and _fixture_uint(event["path_epoch"], 1) and
                             all(event[k] is None for k in ("source_epoch", "sequence", "sample_tick",
                                                            "frame_id", "revision", "payload")),
                             "invalid path event")
            link = links[path]
            if kind == "UP":
                _fixture_require(event["path_epoch"] > link["epoch"], "path restart needs newer epoch")
                link.update(epoch=event["path_epoch"], available=True)
            else:
                _fixture_require(event["path_epoch"] == link["epoch"] and link["available"],
                                 "invalid path loss")
                link["available"] = False
                if not any(r["available"] for r in links.values()):
                    queue.clear()
            state = "PATH_" + kind
        elif kind == "RESET_SOURCE":
            _fixture_require(_fixture_uint(event["source_epoch"], source_epoch + 1) and
                             all(event[k] is None for k in ("path", "path_epoch", "sequence",
                                                            "sample_tick", "frame_id", "revision", "payload")),
                             "source reset needs newer epoch")
            source_epoch = event["source_epoch"]
            last_sequence, last_identity, conflicted = 0, None, False
            queue.clear()
            state = "SOURCE_RESET"
        elif kind == "DRAIN":
            _fixture_require(all(event[k] is None for k in ("path", "path_epoch", "source_epoch",
                                                           "sequence", "sample_tick", "frame_id",
                                                           "revision", "payload")), "invalid drain")
            if queue and any(r["available"] for r in links.values()) and not conflicted:
                item = queue.pop(0)
                outcomes.append({"tick": now, "status": "OBSERVATION_DELIVERED",
                                 "sequence": item["sequence"], "value": item["value"]})
                continue
            state = "UNAVAILABLE"
        else:
            _fixture_require(path in paths and _fixture_uint(event["path_epoch"], 1) and
                             _fixture_uint(event["source_epoch"], 1) and
                             _fixture_uint(event["sequence"], 1) and
                             _fixture_uint(event["sample_tick"]), "invalid frame observation identity")
            link = links[path]
            seq = event["sequence"]
            if not link["available"] or event["path_epoch"] != link["epoch"]:
                state = "PATH_UNAVAILABLE"
            elif event["source_epoch"] != source_epoch or seq < last_sequence:
                state = "STALE_IDENTITY"
            else:
                decoded = decode_signal_fixture(mapping, event["frame_id"], event["payload"], event["revision"])
                quality = cyclic_observation_quality(policy["timing"], event["sample_tick"], now, now)["quality"]
                identity = (event["sample_tick"], event["frame_id"], event["revision"], event["payload"])
                if decoded["status"] != "VALID" or quality != "VALID":
                    state = "MISMATCH" if decoded["status"] == "MISMATCH" else "UNAVAILABLE"
                elif seq == last_sequence:
                    if identity != last_identity:
                        conflicted = True
                        queue.clear()
                        state = "CONFLICT"
                    else:
                        state = "DUPLICATE"
                else:
                    last_sequence, last_identity, conflicted = seq, identity, False
                    if len(queue) >= policy["capacity"]:
                        state = "CAPACITY_DROP_NEW"
                    else:
                        queue.append({"sequence": seq, "value": decoded["value"],
                                      "sample_tick": event["sample_tick"], "receive_tick": now})
                        state = "QUEUED"
        outcomes.append({"tick": now, "status": state})
    return {"status": "SYNTHETIC_OBSERVATION_REPLAY_NOT_ACCEPTED", "mapping_sha256": mapping_digest,
            "outcomes": outcomes, "pending_count": len(queue), "source_epoch": source_epoch,
            "authority_granted": False, "actual_network_asserted": False, "approval_asserted": False}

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
