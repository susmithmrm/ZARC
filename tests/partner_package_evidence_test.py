"""Synthetic partner package audit regression; no customer information."""
import csv
import hashlib
import io
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from partner_package_evidence import audit_partner_packages, QUALITY_TOPICS
from verify_evidence import BASELINE_FIELDS


def raw(value):
    return json.dumps(value, sort_keys=True).encode("utf-8")


def sha(value):
    return hashlib.sha256(value).hexdigest()


def fixture():
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(BASELINE_FIELDS)
    writer.writerow(["ZARC-SUP-017", "OBJ", "ALL", "fixture", "Z10", "T-SUP-017",
                     "Review", "fixture", "G4", "owner", "BASELINED", "NOT RUN"])
    baseline = buffer.getvalue().encode("utf-8")
    plan = dict(schema=1, status="CANDIDATE_NOT_ACCEPTED", baseline_sha256=sha(baseline),
                core_revision="a"*40, common_files={"src/common.c":"b"*64}, variants=[])
    packages = []
    for name in ("alpha", "beta"):
        spec = dict(variant=name, customer_scope="scope-"+name, configuration=name,
                    allocated_prefix="apps/"+name, required_clauses=["clause-1"])
        plan["variants"].append(spec)
        packages.append(dict(schema=1, variant=name, customer_scope=spec["customer_scope"],
            configuration=name, core_revision=plan["core_revision"],
            baseline_sha256=plan["baseline_sha256"], build_ref="fixture",
            independent_review_ref=None, product_allocations=["product-"+name],
            files=[dict(path="src/common.c", sha256="b"*64, scope="COMMON", license_ref="fixture"),
                   dict(path="apps/"+name+"/app.c", sha256="c"*64, scope=spec["customer_scope"],
                        license_ref="fixture")],
            clauses=[dict(id="clause-1", allocation_kind="Z12", allocation_id="ZARC-SUP-017",
                          owner_role="fixture", acceptance_ref=None, confidentiality="CUSTOMER_CONTROLLED",
                          disposition="OPEN")],
            quality={topic:dict(state="OPEN", rationale="fixture", owner_role="fixture",
                                evidence_ref=None) for topic in QUALITY_TOPICS}))
    return plan, baseline, packages


def compare(plan, baseline, packages):
    snapshots = [raw(x) for x in packages]
    for spec, snapshot in zip(plan["variants"], snapshots):
        spec["package_sha256"] = sha(snapshot)
    return audit_partner_packages(plan, baseline, snapshots)


class PartnerEvidenceTests(unittest.TestCase):
    def test_candidate_common_inventory_and_open_clauses(self):
        plan, baseline, packages = fixture()
        result = compare(plan, baseline, packages)
        self.assertTrue(result["declared_common_inventory_matches"])
        self.assertEqual(len(result["variants"]), 2)
        self.assertEqual(result["variants"][0]["mapped_clauses"], 1)
        self.assertFalse(result["actual_data_isolation_verified"])
        self.assertFalse(result["partner_acceptance_asserted"])
        self.assertTrue(any("missing acceptance reference" in x for x in result["open_findings"]))
        self.assertTrue(any("quality review required: FMEA" in x for x in result["open_findings"]))
        packages[0]["clauses"].clear()
        result = compare(plan, baseline, packages)
        self.assertIn("alpha: missing clause: clause-1", result["open_findings"])

    def test_product_allocation_and_refusal_cases(self):
        plan, baseline, packages = fixture()
        packages[0]["clauses"][0].update(allocation_kind="PRODUCT", allocation_id="product-alpha")
        self.assertEqual(compare(plan, baseline, packages)["variants"][0]["mapped_clauses"], 1)
        for mutate in (
            lambda p,v: p.update(status="ACCEPTED"),
            lambda p,v: p.update(baseline_sha256="0"*64),
            lambda p,v: v[0]["files"][0].update(sha256="0"*64),
            lambda p,v: v[0]["files"][1].update(path="apps/beta/app.c"),
            lambda p,v: v[0]["files"][1].update(path="apps/alpha/../beta/app.c"),
            lambda p,v: v[0]["files"][1].update(scope="scope-beta"),
            lambda p,v: v[0]["files"].append(v[0]["files"][0]),
            lambda p,v: v[0]["clauses"][0].update(allocation_id="unallocated"),
            lambda p,v: v[0]["clauses"][0].update(disposition="PASS"),
            lambda p,v: v[0]["quality"].pop("PPAP"),
            lambda p,v: p["variants"][1].update(allocated_prefix="apps/alpha"),
        ):
            plan, baseline, packages = fixture()
            mutate(plan, packages)
            with self.assertRaises(ValueError):
                compare(plan, baseline, packages)

    def test_snapshot_identity(self):
        plan, baseline, packages = fixture()
        compare(plan, baseline, packages)
        snapshots = [raw(x) for x in packages]
        snapshots[1] += b" "
        with self.assertRaisesRegex(ValueError, "digest"):
            audit_partner_packages(plan, baseline, snapshots)


if __name__ == "__main__":
    unittest.main()
