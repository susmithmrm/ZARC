"""Independent group fixtures for offline provider evidence intake."""
import copy
import csv
import hashlib
import io
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from provider_evidence_intake import audit, empty_intake, GROUPS, REFERENCE, ALLOCATION_FIELDS
from swe2_native_evidence import git_output
from verify_evidence import BASELINE_FIELDS, TRACE_FIELDS
from verification_categories import index_baseline


def raw(value):
    return json.dumps(value,sort_keys=True).encode("utf-8")


def sha(value):
    return hashlib.sha256(value).hexdigest()


def csv_bytes(fields,rows):
    buffer=io.StringIO(newline="")
    writer=csv.writer(buffer)
    writer.writerow(fields)
    writer.writerows(rows)
    return buffer.getvalue().encode("utf-8")


def fixture(group):
    ids=sorted(rid for items in GROUPS.values() for rid in items)
    baseline=csv_bytes(BASELINE_FIELDS,[
        [rid,"OBJ","ALL","fixture","Z06","T-"+rid,"Review","fixture acceptance",
         "G3","owner","BASELINED","NOT RUN"] for rid in ids])
    trace=csv_bytes(TRACE_FIELDS,[
        [rid,"Z06","T-"+rid,"Review","fixture acceptance","","","OPEN",
         "Open allocation class: PROVIDER_PEER_REQUIRED; fixture"] for rid in ids])
    plan=dict(schema=1,status="CANDIDATE_NOT_ACCEPTED",reference_commit=REFERENCE,group=group,
              baseline_sha256=sha(baseline),trace_sha256=sha(trace),
              allocations=[dict(id=rid,**{k:"fixture-"+k for k in ALLOCATION_FIELDS})
                           for rid in GROUPS[group]])
    data=b"synthetic evidence only"
    artifact=sha(data)
    observations=dict(schema=1,group=group,records=[
        dict(id=row["id"],case=case,provider=row["provider"],version=row["version"],
             configuration=row["configuration"],status="DECLARED_MATCH",expected_ref="fixture",
             observed_ref="fixture",artifact_sha256=artifact)
        for row in plan["allocations"] for case in GROUPS[group][row["id"]]])
    return group,baseline,trace,plan,observations,{artifact:data}


def compare(group,baseline,trace,plan,observations,artifacts):
    p=raw(plan)
    return audit(group,baseline,trace,p,raw(dict(observations,allocation_sha256=sha(p))),artifacts)


class ProviderEvidenceTests(unittest.TestCase):
    def assert_group(self,group,count):
        result=compare(*fixture(group))
        self.assertEqual(len(result["requirements"]),count)
        self.assertEqual(result["requirements_with_missing_or_mismatched_declarations"],0)
        self.assertTrue(all(r["canonical_verdict"]=="NOT RUN" and not r["acceptance_asserted"]
                            for r in result["requirements"]))
        self.assertFalse(result["conformance_asserted"])
        self.assertFalse(result["actual_provider_execution_verified"])
        self.assertFalse(result["artifact_provenance_verified"])

    def test_network_and_service_group(self):
        self.assert_group("NETWORK_AND_SERVICE",8)

    def test_engineering_exchange_group(self):
        self.assert_group("ENGINEERING_EXCHANGE",4)

    def test_host_and_hardware_group(self):
        self.assert_group("HOST_AND_HARDWARE",3)

    def test_security_and_model_group(self):
        self.assert_group("SECURITY_AND_MODEL_ASSURANCE",5)

    def test_catalog_matches_real_canonical_membership(self):
        ids=[rid for items in GROUPS.values() for rid in items]
        self.assertEqual(len(ids),20)
        self.assertEqual(len(set(ids)),20)
        baseline=index_baseline((ROOT/"docs/architecture/12-Requirements-Verification.csv").read_bytes())
        self.assertTrue(set(ids)<=set(baseline))

    def test_empty_templates_from_exact_repository_reference(self):
        baseline=git_output(ROOT,"cat-file","blob",REFERENCE+":docs/architecture/12-Requirements-Verification.csv")
        trace=git_output(ROOT,"cat-file","blob",REFERENCE+":docs/REQUIREMENT-TRACE.csv")
        count=0
        for group,cases in GROUPS.items():
            allocation,observations=empty_intake(group,baseline,trace)
            result=audit(group,baseline,trace,allocation,observations,{})
            self.assertEqual(len(result["requirements"]),len(cases))
            self.assertEqual(result["requirements_with_missing_or_mismatched_declarations"],len(cases))
            self.assertEqual(result["case_counts"],{"MISSING":sum(map(len,cases.values()))})
            self.assertFalse(result["approval_asserted"])
            count+=len(cases)
        self.assertEqual(count,20)

    def test_missing_and_failed_evidence_are_retained(self):
        g,b,t,p,o,a=fixture("NETWORK_AND_SERVICE")
        p["allocations"][0]["review_ref"]=None
        o["records"][0]["status"]="DECLARED_MISMATCH"
        o["records"].pop(1)
        result=compare(g,b,t,p,o,{})
        findings=[f for r in result["requirements"] for f in r["findings"]]
        self.assertIn("MISSING_ALLOCATION:review_ref",findings)
        self.assertTrue(any(f.endswith(":DECLARED_MISMATCH") for f in findings))
        self.assertTrue(any(f.endswith(":MISSING") for f in findings))
        self.assertTrue(any(f.endswith(":ARTIFACT_BYTES_UNAVAILABLE") for f in findings))
        self.assertFalse(result["approval_asserted"])

    def test_identity_and_disposition_refusal(self):
        for mutate in (
            lambda p,o,a:p.update(status="ACCEPTED"),
            lambda p,o,a:p.update(reference_commit="wrong"),
            lambda p,o,a:p["allocations"].pop(),
            lambda p,o,a:p["allocations"].append(copy.deepcopy(p["allocations"][0])),
            lambda p,o,a:o["records"][0].update(version="different"),
            lambda p,o,a:o["records"][0].update(status="PASS"),
            lambda p,o,a:o["records"][0].update(status="NOT_RUN"),
            lambda p,o,a:o["records"].append(copy.deepcopy(o["records"][0])),
            lambda p,o,a:o["records"][0].update(case="unallocated"),
            lambda p,o,a:a.update({"0"*64:b"wrong digest"}),
        ):
            g,b,t,p,o,a=fixture("ENGINEERING_EXCHANGE")
            mutate(p,o,a)
            with self.assertRaises(ValueError):
                compare(g,b,t,p,o,a)

    def test_reference_snapshot_scope_and_digest(self):
        g,b,t,p,o,a=fixture("HOST_AND_HARDWARE")
        with self.assertRaises(ValueError):
            compare(g,b,t+b" ",p,o,a)
        p["trace_sha256"]=sha(t.replace(b"PROVIDER_PEER_REQUIRED",b"INDEPENDENT_APPROVAL_REQUIRED"))
        with self.assertRaisesRegex(ValueError,"reference provider scope"):
            compare(g,b,t.replace(b"PROVIDER_PEER_REQUIRED",b"INDEPENDENT_APPROVAL_REQUIRED"),p,o,a)


if __name__=="__main__":
    unittest.main()
