"""Synthetic market review inputs; no interpretation of legal obligations."""
import csv
import hashlib
import io
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from market_applicability import audit, TOPICS, STAGES
from verify_evidence import BASELINE_FIELDS


def raw(value):
    return json.dumps(value, sort_keys=True).encode("utf-8")


def sha(value):
    return hashlib.sha256(value).hexdigest()


def fixture():
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(BASELINE_FIELDS)
    for rid in ("ZARC-ADOPT-027", "ZARC-ADOPT-030"):
        writer.writerow([rid,"OBJ","ALL","fixture","Z08","T-"+rid,"Review",
                         "fixture","G4","owner","BASELINED","NOT RUN"])
    baseline = buffer.getvalue().encode("utf-8")
    plan = dict(schema=1, status="CANDIDATE_NOT_ACCEPTED", product="fixture",
                configuration="fixture", revision="a"*40,
                markets=[dict(id="market", jurisdiction="fixture-jurisdiction",
                              sector="fixture-sector", vehicle_scope="SELECTED", scope_ref="fixture")],
                obligations=[])
    for topic in TOPICS:
        plan["obligations"].append(dict(id=topic, market="market", topic=topic,
            reference="synthetic reference", edition="fixture-v1",
            requirements=["ZARC-ADOPT-027" if topic=="VEHICLE_UPDATE" else "ZARC-ADOPT-030"],
            owner_role="SYSTEM_APPROVAL_HOLDER", applicability="PROPOSED_APPLICABLE",
            rationale="synthetic allocation", required_evidence=["fixture"]))
    evidence = dict(schema=1, product=plan["product"], configuration=plan["configuration"],
                    revision=plan["revision"], records=[
        dict(obligation=row["id"], market="market", reviewer_ref="fixture-reviewer",
             review_ref="fixture-review", evidence={"fixture":"b"*64},
             configuration_stages={stage:"c"*64 for stage in STAGES}, status="DECLARED")
        for row in plan["obligations"]])
    return plan, baseline, evidence


def compare(plan, baseline, evidence):
    data = raw(evidence)
    return audit(dict(plan, baseline_sha256=sha(baseline), evidence_sha256=sha(data)),
                 baseline, data)


class MarketApplicabilityTests(unittest.TestCase):
    def test_complete_supplied_inventory_never_grants_approval(self):
        result = compare(*fixture())
        self.assertEqual(result["open_findings"], [])
        self.assertFalse(result["legal_applicability_verified"])
        self.assertFalse(result["configuration_identity_verified"])
        self.assertFalse(result["type_approval_asserted"])
        self.assertFalse(result["release_authorized"])

    def test_missing_topics_stage_and_review(self):
        p,b,e = fixture()
        p["obligations"].pop()
        e["records"].pop()
        row = next(r for r in e["records"] if r["obligation"]=="VEHICLE_UPDATE")
        row.update(review_ref=None,evidence={})
        row["configuration_stages"]["observed"] = None
        result = compare(p,b,e)
        reasons = {x["reason"] for x in result["open_findings"]}
        self.assertTrue({"TOPIC_UNALLOCATED","REVIEW_REFERENCE_MISSING",
                         "MISSING_EVIDENCE:fixture","MISSING_CONFIGURATION_STAGE:observed"} <= reasons)

    def test_proposed_exclusion_and_missing_evidence_stay_open(self):
        p,b,e = fixture()
        p["obligations"][0]["applicability"] = "PROPOSED_NOT_APPLICABLE"
        e["records"].pop(0)
        reasons = {x["reason"] for x in compare(p,b,e)["open_findings"]}
        self.assertIn("APPLICABILITY_REVIEW_REQUIRED", reasons)
        self.assertIn("EVIDENCE_UNAVAILABLE", reasons)

    def test_refuses_inconsistent_inputs(self):
        for mutate in (
            lambda p,e: p.update(status="APPROVED"),
            lambda p,e: p["markets"].append(dict(p["markets"][0], id="other")),
            lambda p,e: p["obligations"][0].update(requirements=["unknown"]),
            lambda p,e: next(r for r in p["obligations"] if r["topic"]=="VEHICLE_UPDATE").update(requirements=["ZARC-ADOPT-030"]),
            lambda p,e: e.update(revision="d"*40),
            lambda p,e: e["records"][0].update(market="other"),
            lambda p,e: e["records"][0].update(status="PASS"),
            lambda p,e: e["records"][0].update(status="UNAVAILABLE"),
            lambda p,e: e["records"][0]["evidence"].update(other="b"*64),
            lambda p,e: e["records"].append(e["records"][0]),
        ):
            p,b,e = fixture()
            mutate(p,e)
            with self.assertRaises(ValueError):
                compare(p,b,e)

    def test_snapshot_identity(self):
        p,b,e = fixture()
        data = raw(e)
        p.update(baseline_sha256=sha(b), evidence_sha256=sha(data))
        with self.assertRaisesRegex(ValueError,"snapshot"):
            audit(p,b,data+b" ")


if __name__ == "__main__":
    unittest.main()
