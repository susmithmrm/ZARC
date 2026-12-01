"""Synthetic assurance work-product change exercise; no actual product data."""
import csv
import hashlib
import io
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from assurance_work_product import audit, DOMAINS
from verify_evidence import BASELINE_FIELDS


def raw(value):
    return json.dumps(value, sort_keys=True).encode("utf-8")


def sha(value):
    return hashlib.sha256(value).hexdigest()


def fixture():
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(BASELINE_FIELDS)
    ids = ("ZARC-ADOPT-025", "ZARC-ADOPT-026", "ZARC-ASR-003")
    for rid in ids:
        writer.writerow([rid, "OBJ", "ALL", "fixture", "Z08", "T-"+rid,
                         "Review", "fixture", "G4", "owner", "BASELINED", "NOT RUN"])
    baseline = buffer.getvalue().encode("utf-8")
    plan = dict(schema=1, status="CANDIDATE_NOT_ACCEPTED", product="fixture",
                configuration="fixture", base="a"*40, head="b"*40,
                scope_ref="fixture", work_products=[
                    dict(id="safety", requirements=[ids[0]], stage="VERIFICATION",
                         owner_role="fixture", inputs=["HARDWARE","TIMING","INDEPENDENCE"],
                         independent_review_required=True, acceptance_ref="fixture"),
                    dict(id="lifecycle", requirements=[ids[1],ids[2]], stage="MAINTENANCE",
                         owner_role="fixture", inputs=["SOFTWARE"],
                         independent_review_required=False, acceptance_ref="fixture")])
    before = dict(schema=1, product="fixture", configuration="fixture",
                  revision=plan["base"], domains={d:"c"*64 for d in DOMAINS})
    after = dict(before, revision=plan["head"], domains=dict(before["domains"]))
    evidence = dict(schema=1, product="fixture", configuration="fixture", revision=plan["head"],
                    records=[dict(id=spec["id"], revision=plan["head"], work_product_sha256="d"*64,
                                  author_ref="author", reviewer_ref="reviewer", review_ref="fixture",
                                  verification_ref="fixture", status="DECLARED")
                             for spec in plan["work_products"]])
    return plan, baseline, before, after, evidence


def compare(plan, baseline, before, after, evidence):
    snapshots = (baseline, raw(before), raw(after), raw(evidence))
    plan = dict(plan, **dict(zip(("baseline_sha256","before_sha256","after_sha256","evidence_sha256"),
                                map(sha, snapshots))))
    return audit(plan, *snapshots)


class AssuranceWorkProductTests(unittest.TestCase):
    def test_complete_declared_records_do_not_authorize_release(self):
        result = compare(*fixture())
        self.assertEqual(result["open_findings"], [])
        self.assertTrue(result["release_blocked"])
        self.assertFalse(result["release_authorized"])
        self.assertFalse(result["independence_verified"])

    def test_controlled_change_and_unknown_inputs(self):
        p,b,a,h,e = fixture()
        h["domains"].update(HARDWARE="e"*64, TIMING=None)
        result = compare(p,b,a,h,e)
        self.assertEqual(result["domain_changes"]["HARDWARE"], "CHANGED")
        self.assertEqual(result["domain_changes"]["TIMING"], "UNRESOLVED")
        self.assertEqual(result["impacted_requirements"], ["ZARC-ADOPT-025"])
        self.assertIn("REVERIFICATION_REQUIRED", next(x for x in result["records"] if x["id"]=="safety")["findings"])
        e["records"][0].update(reviewer_ref="author", revision=p["base"], verification_ref=None)
        result = compare(p,b,a,h,e)
        reasons = next(x for x in result["records"] if x["id"]=="safety")["findings"]
        for reason in ("STALE_REVISION","INDEPENDENCE_UNRESOLVED","VERIFICATION_REFERENCE_MISSING"):
            self.assertIn(reason, reasons)

    def test_missing_work_products_remain_open(self):
        p,b,a,h,e = fixture()
        e["records"].clear()
        result = compare(p,b,a,h,e)
        self.assertEqual(sum(x["reason"]=="WORK_PRODUCT_UNAVAILABLE" for x in result["open_findings"]),2)

    def test_refusal_cases(self):
        for mutate in (
            lambda p,a,h,e: p.update(status="ACCEPTED"),
            lambda p,a,h,e: h["domains"].pop("INDEPENDENCE"),
            lambda p,a,h,e: h.update(configuration="other"),
            lambda p,a,h,e: p["work_products"][0].update(requirements=["unknown"]),
            lambda p,a,h,e: p["work_products"][0].update(independent_review_required=False),
            lambda p,a,h,e: p["work_products"][0].update(inputs=["HARDWARE"]),
            lambda p,a,h,e: e["records"].append(e["records"][0]),
            lambda p,a,h,e: e["records"][0].update(status="PASS"),
            lambda p,a,h,e: e["records"][0].update(status="UNAVAILABLE"),
        ):
            p,b,a,h,e = fixture()
            mutate(p,a,h,e)
            with self.assertRaises(ValueError):
                compare(p,b,a,h,e)

    def test_exact_snapshot_binding(self):
        p,b,a,h,e = fixture()
        snapshots = (b, raw(a), raw(h), raw(e))
        p.update(**dict(zip(("baseline_sha256","before_sha256","after_sha256","evidence_sha256"),
                            map(sha,snapshots))))
        with self.assertRaisesRegex(ValueError,"snapshot"):
            audit(p,b,snapshots[1],snapshots[2],snapshots[3]+b" ")


if __name__ == "__main__":
    unittest.main()
