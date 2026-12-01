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
