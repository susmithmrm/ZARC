"""Offline synthetic partner-package audit; does not build, authorize, or certify."""
import re

from verification_categories import exact, require, text, index_baseline
from resource_headroom import digest
from evidence_io import loads

QUALITY_TOPICS = ("IATF_CUSTOMER_SPECIFIC", "APQP", "PPAP", "VDA_2",
                  "FMEA", "8D", "FIELD_CHANGE")
MAX_ITEMS = 4096


def sha(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def identity(value):
    return text(value) and value == value.strip()


def path(value):
    return (identity(value) and not value.startswith("/") and "\\" not in value
            and ":" not in value and all(part not in ("", ".", "..") for part in value.split("/")))


def audit_partner_packages(plan, baseline_raw, packages_raw):
    """SUP-011/017: compare declared file inventories and controlled clause mappings.

    Only synthetic or authorized metadata is in scope. Digests bind supplied
    bytes but do not prove their origin or the contents of referenced artifacts.
    """
    exact(plan, ("schema", "status", "baseline_sha256", "core_revision",
                 "common_files", "variants"), "partner plan")
    require(type(plan["schema"]) is int and plan["schema"] == 1
            and plan["status"] == "CANDIDATE_NOT_ACCEPTED", "unsupported plan")
    require(isinstance(baseline_raw, bytes) and 0 < len(baseline_raw) <= 2 * 1024 * 1024
            and sha(plan["baseline_sha256"]) and digest(baseline_raw) == plan["baseline_sha256"],
            "baseline snapshot mismatch")
    baseline = index_baseline(baseline_raw)
    require(sha(plan["baseline_sha256"]) and isinstance(plan["core_revision"], str)
            and re.fullmatch(r"[0-9a-f]{40}", plan["core_revision"]), "invalid plan identity")
    require(isinstance(plan["common_files"], dict) and 0 < len(plan["common_files"]) <= MAX_ITEMS
            and all(path(k) and sha(v) for k,v in plan["common_files"].items()), "invalid common inventory")
    require(isinstance(plan["variants"], list) and len(plan["variants"]) == 2,
            "exactly two declared variants required")
    require(isinstance(packages_raw, list) and len(packages_raw) == 2, "two supplied package snapshots required")
    identities, partitions, outputs = set(), [], []
    findings = []
    for spec, raw in zip(plan["variants"], packages_raw):
        exact(spec, ("variant", "customer_scope", "configuration", "package_sha256",
                     "allocated_prefix", "required_clauses"), "variant allocation")
        require(all(identity(spec[k]) for k in ("variant", "customer_scope", "configuration"))
                and spec["variant"] not in identities and spec["customer_scope"] != "COMMON",
                "duplicate/invalid variant")
        identities.add(spec["variant"])
        prefix = spec["allocated_prefix"]
        require(path(prefix), "invalid private allocation prefix")
        require(all(not (prefix == old or prefix.startswith(old + "/") or old.startswith(prefix + "/"))
                    for old in partitions), "overlapping private allocations")
        partitions.append(prefix)
        require(not any(k == prefix or k.startswith(prefix + "/") for k in plan["common_files"]),
                "private allocation overlaps common files")
        required = spec["required_clauses"]
        require(isinstance(required, list) and 0 < len(required) <= MAX_ITEMS
                and all(identity(k) for k in required) and len(set(required)) == len(required),
                "invalid clause inventory")
        require(isinstance(raw, bytes) and 0 < len(raw) <= 2 * 1024 * 1024
                and sha(spec["package_sha256"]) and digest(raw) == spec["package_sha256"],
                "package digest mismatch")
        package = loads(raw.decode("utf-8"))
        exact(package, ("schema", "variant", "customer_scope", "configuration", "core_revision",
                        "baseline_sha256", "files", "build_ref", "independent_review_ref",
                        "product_allocations", "clauses", "quality"), "package")
        require(type(package["schema"]) is int and package["schema"] == 1
                and all(package[k] == spec[k] for k in ("variant", "customer_scope", "configuration"))
                and all(package[k] == plan[k] for k in ("core_revision", "baseline_sha256")),
                "package identity mismatch")
        name = spec["variant"]
        def finding(reason):
            findings.append(name + ": " + reason)
        for k in ("build_ref", "independent_review_ref"):
            require(package[k] is None or identity(package[k]), "invalid evidence reference")
            if package[k] is None:
                finding("missing " + k)
        files = package["files"]
        require(isinstance(files, list) and 0 < len(files) <= MAX_ITEMS, "invalid file inventory")
        file_ids, private, common = set(), set(), set()
        for row in files:
            exact(row, ("path", "sha256", "scope", "license_ref"), "file")
            loc = row["path"]
            require(path(loc) and loc not in file_ids and sha(row["sha256"])
                    and identity(row["license_ref"]), "invalid/duplicate file or license reference")
            file_ids.add(loc)
            if loc in plan["common_files"]:
                require(row["scope"] == "COMMON" and row["sha256"] == plan["common_files"][loc],
                        "common source differs")
                common.add(loc)
            else:
                require(loc.startswith(prefix + "/") and row["scope"] == spec["customer_scope"],
                        "undeclared or cross-customer file")
                private.add(loc)
        require(common == set(plan["common_files"]), "missing common source")
        if not private:
            finding("missing private application inventory")
        product = package["product_allocations"]
        require(isinstance(product, list) and len(product) <= MAX_ITEMS
                and all(identity(x) and x not in baseline for x in product)
                and len(set(product)) == len(product), "invalid product allocation inventory")
        clauses = package["clauses"]
        require(isinstance(clauses, list) and len(clauses) <= len(required), "invalid clauses")
        seen = set()
        for row in clauses:
            exact(row, ("id", "allocation_kind", "allocation_id", "owner_role",
                        "acceptance_ref", "confidentiality", "disposition"), "clause")
            rid = row["id"]
            require(identity(rid) and rid in required and rid not in seen, "unknown or duplicate clause")
            seen.add(rid)
            require(identity(row["allocation_id"]) and
                    ((row["allocation_kind"] == "Z12" and row["allocation_id"] in baseline) or
                     (row["allocation_kind"] == "PRODUCT" and row["allocation_id"] in product)),
                    "unknown clause allocation")
            require(identity(row["owner_role"]) and row["confidentiality"] in ("PUBLIC_METADATA", "CUSTOMER_CONTROLLED")
                    and row["disposition"] == "OPEN", "unsupported clause disposition")
            require(row["acceptance_ref"] is None or identity(row["acceptance_ref"]), "invalid acceptance reference")
            if row["acceptance_ref"] is None:
                finding("missing acceptance reference: " + rid)
        for rid in sorted(set(required) - seen):
            finding("missing clause: " + rid)
        quality = package["quality"]
        exact(quality, QUALITY_TOPICS, "quality inventory")
        for topic in QUALITY_TOPICS:
            row = quality[topic]
            exact(row, ("state", "rationale", "owner_role", "evidence_ref"), "quality topic")
            require(row["state"] in ("OPEN", "DECLARED_CONTRACTED", "PROPOSED_NOT_APPLICABLE")
                    and identity(row["rationale"]) and identity(row["owner_role"]), "invalid quality disposition")
            require(row["evidence_ref"] is None or identity(row["evidence_ref"]), "invalid quality reference")
            if row["state"] != "DECLARED_CONTRACTED" or row["evidence_ref"] is None:
                finding("quality review required: " + topic)
        outputs.append({"variant": name, "customer_scope": spec["customer_scope"],
                        "common_count": len(common), "private_count": len(private),
                        "mapped_clauses": len(seen), "required_clauses": len(required)})
    require(plan["variants"][0]["customer_scope"] != plan["variants"][1]["customer_scope"]
            and plan["variants"][0]["configuration"] != plan["variants"][1]["configuration"],
            "distinct customer scopes and configurations required")
    return {"schema": 1, "status": "PARTNER_PACKAGE_CANDIDATE_NOT_ACCEPTED",
            "core_revision": plan["core_revision"], "variants": outputs, "open_findings": findings,
            "declared_common_inventory_matches": True, "actual_build_asserted": False,
            "actual_data_isolation_verified": False, "license_rights_verified": False,
            "independent_review_asserted": False, "partner_acceptance_asserted": False,
            "platform_certification_asserted": False}
