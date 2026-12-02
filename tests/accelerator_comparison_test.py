"""Synthetic fixed-integer provider comparison, no device execution."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from accelerator_comparison import audit


def raw(value):
    return json.dumps(value, sort_keys=True).encode("utf-8")


def sha(value):
    return hashlib.sha256(value).hexdigest()


def fixture():
    providers = {role: dict(id=role+"-fixture",version="fixture-v1",artifact_sha256="b"*64,
                           operations=["dot"],alignment_bytes=4,max_memory_bytes=128,timeout_ticks=10)
                 for role in ("cpu","accelerator")}
    plan = dict(schema=1,status="CANDIDATE_NOT_ACCEPTED",configuration="fixture",
                revision="a"*40,precision="FIXED_INT32",contract_version="fixture-v1",
                providers=providers,cases=[
                    dict(id=cid,operation=op,input_sha256="c"*64,output_count=2,unit="fixture",
                         tolerance=1,buffer_alignment_bytes=4,memory_budget_bytes=128)
                    for cid,op in (("normal","dot"),("unsupported","unselected"))])
    results = []
    for role,p in providers.items():
        results.append(dict(schema=1,provider=p["id"],version=p["version"],artifact_sha256=p["artifact_sha256"],
            configuration=plan["configuration"],revision=plan["revision"],contract_version=plan["contract_version"],
            precision=plan["precision"],results=[
                dict(case="normal",input_sha256="c"*64,unit="fixture",status="VALID",values=[1,2],memory_bytes=128,elapsed_ticks=10),
                dict(case="unsupported",input_sha256="c"*64,unit="fixture",status="UNSUPPORTED",
                     values=None,memory_bytes=None,elapsed_ticks=None)]))
    return plan,*results


def compare(plan,cpu,accelerator):
    a,b=raw(cpu),raw(accelerator)
    return audit(dict(plan,cpu_sha256=sha(a),accelerator_sha256=sha(b)),a,b)


class AcceleratorComparisonTests(unittest.TestCase):
    def test_exact_tolerance_and_resource_boundary(self):
        p,c,a=fixture()
        a["results"][0]["values"]=[2,2]
        r=compare(p,c,a)
        self.assertTrue(r["declared_fixture_matches"])
        self.assertEqual(r["comparable_cases"],1)
        self.assertFalse(r["provider_admitted"])
        self.assertFalse(r["actual_provider_execution_verified"])
        a["results"][0]["values"]=[3,2]
        self.assertFalse(compare(p,c,a)["declared_fixture_matches"])

    def test_missing_unsupported_and_failed_results(self):
        p,c,a=fixture()
        a["results"].pop()
        self.assertIn("accelerator:MISSING_RESULT",
                      {x["reason"] for x in compare(p,c,a)["open_findings"]})
        p,c,a=fixture()
        a["results"][1]["status"]="UNAVAILABLE"
        self.assertIn("accelerator:EXPECTED_UNSUPPORTED",
                      {x["reason"] for x in compare(p,c,a)["open_findings"]})
        p,c,a=fixture()
        a["results"][0].update(status="TIMEOUT",values=None,memory_bytes=None,elapsed_ticks=None)
        reasons={x["reason"] for x in compare(p,c,a)["open_findings"]}
        self.assertIn("accelerator:SUPPORTED_OPERATION_FAILED",reasons)
        self.assertIn("NO_COMPARABLE_OUTPUTS",reasons)

    def test_resource_limit(self):
        for key in ("memory_bytes","elapsed_ticks"):
            p,c,a=fixture()
            a["results"][0][key]+=1
            self.assertIn("accelerator:RESOURCE_OR_TIMEOUT_LIMIT",
                          {x["reason"] for x in compare(p,c,a)["open_findings"]})

    def test_refusal_cases(self):
        for mutate in (
            lambda p,c,a: p.update(status="ACCEPTED"),
            lambda p,c,a: p["cases"].pop(),
            lambda p,c,a: p["providers"]["cpu"].update(alignment_bytes=3),
            lambda p,c,a: p["cases"][0].update(buffer_alignment_bytes=2),
            lambda p,c,a: p["cases"][0].update(memory_budget_bytes=129),
            lambda p,c,a: p["providers"]["cpu"]["operations"].append("untested"),
            lambda p,c,a: a.update(contract_version="wrong"),
            lambda p,c,a: a["results"][0].update(values=[True,2]),
            lambda p,c,a: a["results"][0].update(input_sha256="d"*64),
            lambda p,c,a: a["results"].append(copy.deepcopy(a["results"][0])),
            lambda p,c,a: a["results"][1].update(values=[1,2]),
        ):
            p,c,a=fixture()
            mutate(p,c,a)
            with self.assertRaises(ValueError):
                compare(p,c,a)

    def test_exact_snapshot_binding(self):
        p,c,a=fixture()
        c,a=raw(c),raw(a)
        p.update(cpu_sha256=sha(c),accelerator_sha256=sha(a))
        with self.assertRaisesRegex(ValueError,"snapshot"):
            audit(p,c,a+b" ")


if __name__ == "__main__":
    unittest.main()
