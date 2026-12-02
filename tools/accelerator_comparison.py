"""Offline comparison of supplied fixed-point advisory-provider observations.

No accelerator, model runtime, device access, or control authority is used.
"""
import re
from evidence_io import loads
from resource_headroom import digest, fields, require, uint

MAX_CASES = 256
MAX_VALUES = 1024
MAX_BYTES = 2 * 1024 * 1024
MAX_INT = (1 << 31) - 1


def identity(value):
    return isinstance(value, str) and 0 < len(value) <= 256 and value == value.strip()


def sha(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def signed(value):
    return type(value) is int and -MAX_INT-1 <= value <= MAX_INT


def vector(values, size):
    return isinstance(values, list) and len(values) == size and all(signed(v) for v in values)


def read_snapshot(raw, expected):
    require(isinstance(raw, bytes) and 0 < len(raw) <= MAX_BYTES
            and sha(expected) and digest(raw) == expected, "snapshot identity mismatch")
    return loads(raw.decode("utf-8"))


def audit(plan, cpu_raw, accelerator_raw):
    fields(plan, {"schema", "status", "configuration", "revision", "precision",
                  "contract_version", "cpu_sha256", "accelerator_sha256",
                  "providers", "cases"}, "comparison plan")
    require(type(plan["schema"]) is int and plan["schema"] == 1
            and plan["status"] == "CANDIDATE_NOT_ACCEPTED"
            and plan["precision"] == "FIXED_INT32"
            and identity(plan["configuration"]) and identity(plan["contract_version"])
            and isinstance(plan["revision"], str)
            and re.fullmatch(r"[0-9a-f]{40}", plan["revision"]), "invalid comparison identity")
    fields(plan["providers"], {"cpu", "accelerator"}, "providers")
    providers = plan["providers"]
    for role, provider in providers.items():
        fields(provider, {"id", "version", "artifact_sha256", "operations", "alignment_bytes",
                          "max_memory_bytes", "timeout_ticks"}, "provider")
        require(identity(provider["id"]) and identity(provider["version"])
                and sha(provider["artifact_sha256"]), "invalid provider identity")
        ops = provider["operations"]
        require(isinstance(ops, list) and len(ops) <= MAX_CASES and all(identity(x) for x in ops)
                and len(set(ops)) == len(ops), "invalid operation inventory")
        a = provider["alignment_bytes"]
        require(uint(a, 1, 4096) and a & (a - 1) == 0
                and uint(provider["max_memory_bytes"], 1)
                and uint(provider["timeout_ticks"], 1), "invalid capability allocation")
    require(providers["cpu"]["id"] != providers["accelerator"]["id"], "distinct providers required")
    require(isinstance(plan["cases"], list) and 0 < len(plan["cases"]) <= MAX_CASES,
            "invalid case inventory")
    cases = {}
    covered = {role: set() for role in providers}
    common = set(providers["cpu"]["operations"]) & set(providers["accelerator"]["operations"])
    unsupported = {role: False for role in providers}
    for row in plan["cases"]:
        fields(row, {"id", "operation", "input_sha256", "output_count", "unit",
                     "tolerance", "buffer_alignment_bytes", "memory_budget_bytes"}, "case")
        cid, op = row["id"], row["operation"]
        require(identity(cid) and cid not in cases and identity(op) and identity(row["unit"])
                and sha(row["input_sha256"]) and uint(row["output_count"], 1, MAX_VALUES)
                and uint(row["tolerance"], 0, (1 << 32)-1)
                and uint(row["memory_budget_bytes"], 1), "invalid case allocation")
        a = row["buffer_alignment_bytes"]
        require(uint(a, 1, 4096) and a & (a - 1) == 0, "invalid declared buffer alignment")
        for role, p in providers.items():
            if op in p["operations"]:
                require(a % p["alignment_bytes"] == 0
                        and row["memory_budget_bytes"] <= p["max_memory_bytes"],
                        "case exceeds declared provider capability")
                covered[role].add(op)
            else:
                unsupported[role] = True
        cases[cid] = row
    require(bool(common) and all(covered[role] == set(p["operations"])
                for role, p in providers.items()) and all(unsupported.values()),
            "missing supported comparison or unsupported-operation fixtures")

    def read(raw, key, role):
        provider = providers[role]
        record = read_snapshot(raw, plan[key])
        fields(record, {"schema", "provider", "version", "artifact_sha256", "configuration",
                        "revision", "contract_version", "precision", "results"}, "results")
        require(type(record["schema"]) is int and record["schema"] == 1
                and record["provider"] == provider["id"] and record["version"] == provider["version"]
                and record["artifact_sha256"] == provider["artifact_sha256"]
                and all(record[k] == plan[k] for k in ("configuration","revision","contract_version","precision")),
                "provider result identity mismatch")
        require(isinstance(record["results"], list) and len(record["results"]) <= len(cases),
                "invalid result inventory")
        result = {}
        for row in record["results"]:
            fields(row, {"case", "input_sha256", "unit", "status", "values",
                         "memory_bytes", "elapsed_ticks"}, "result")
            cid = row["case"]
            require(identity(cid) and cid in cases and cid not in result, "unexpected or duplicate case")
            case = cases[cid]
            require(row["input_sha256"] == case["input_sha256"] and row["unit"] == case["unit"],
                    "result input or unit mismatch")
            require(row["status"] in ("VALID", "UNSUPPORTED", "UNAVAILABLE", "TIMEOUT", "FAILED"),
                    "invalid result status")
            if row["status"] == "VALID":
                require(vector(row["values"], case["output_count"]) and uint(row["memory_bytes"])
                        and uint(row["elapsed_ticks"]), "invalid valid-result fields")
            else:
                require(row["values"] is None and row["memory_bytes"] is None
                        and row["elapsed_ticks"] is None, "nonvalid result asserts a value or measurement")
            result[cid] = row
        return result

    cpu = read(cpu_raw, "cpu_sha256", "cpu")
    accel = read(accelerator_raw, "accelerator_sha256", "accelerator")
    records, findings = [], []
    comparable = 0
    for cid, case in sorted(cases.items()):
        entries = {"cpu": cpu.get(cid), "accelerator": accel.get(cid)}
        reasons = []
        for role, row in entries.items():
            supported = case["operation"] in providers[role]["operations"]
            if row is None:
                reasons.append(role + ":MISSING_RESULT")
            elif supported and row["status"] != "VALID":
                reasons.append(role + ":SUPPORTED_OPERATION_FAILED")
            elif not supported and row["status"] != "UNSUPPORTED":
                reasons.append(role + ":EXPECTED_UNSUPPORTED")
            elif supported and (row["memory_bytes"] > case["memory_budget_bytes"]
                                or row["elapsed_ticks"] > providers[role]["timeout_ticks"]):
                reasons.append(role + ":RESOURCE_OR_TIMEOUT_LIMIT")
        maximum = None
        if case["operation"] in common and all(row is not None and row["status"] == "VALID"
                                              for row in entries.values()):
            comparable += 1
            maximum = max(abs(a-b) for a,b in zip(entries["cpu"]["values"], entries["accelerator"]["values"]))
            if maximum > case["tolerance"]:
                reasons.append("TOLERANCE_EXCEEDED")
        records.append({"case": cid, "operation": case["operation"], "max_difference": maximum,
                        "tolerance": case["tolerance"], "findings": reasons})
        findings.extend({"case": cid, "reason": reason} for reason in reasons)
    if not comparable:
        findings.append({"case": None, "reason": "NO_COMPARABLE_OUTPUTS"})
    return {"schema": 1, "status": "ACCELERATOR_COMPARISON_NOT_ACCEPTED",
            "configuration": plan["configuration"], "revision": plan["revision"],
            "contract_version": plan["contract_version"], "records": records,
            "open_findings": findings, "declared_fixture_matches": not findings,
            "comparable_cases": comparable, "actual_provider_execution_verified": False,
            "actual_resource_measurements_verified": False, "provider_admitted": False,
            "approval_asserted": False, "physical_validation_asserted": False}
