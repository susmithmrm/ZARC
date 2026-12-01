"""Synthetic comparison regression; no simulator or physical execution."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from cosimulation_evidence import audit, PROFILE


def raw(value):
    return json.dumps(value, sort_keys=True).encode("utf-8")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def fixture():
    scenario = {"schema": 1, "profile": PROFILE, "seed": 1, "timebase": "fixture",
                "step_ticks": 10, "inputs": [{"tick": 0, "indicator_request": 0},
                                            {"tick": 10, "indicator_request": 1}]}
    plan = {"schema": 1, "status": "CANDIDATE_NOT_ACCEPTED", "profile": PROFILE,
            "native_provider": "native-fixture", "peer_provider": "peer-fixture",
            "configuration": "fixture", "timebase": "fixture", "step_ticks": 10,
            "seed": 1, "unit": "fixed fixture unit", "tolerance": 1,
            "limitations": ["synthetic values only"]}
    def trace(provider):
        return {"schema": 1, "profile": PROFILE, "provider": provider,
                "configuration": "fixture", "scenario_sha256": sha(raw(scenario)),
                "unit": plan["unit"], "timebase": plan["timebase"],
                "outputs": [{"tick": 0, "state": "VALID", "value": 0},
                            {"tick": 10, "state": "VALID", "value": 1}]}
    return plan, scenario, trace(plan["native_provider"]), trace(plan["peer_provider"])


def compare(plan, scenario, native, peer):
    data = [raw(x) for x in (scenario, native, peer)]
    plan = dict(plan, **dict(zip(("scenario_sha256", "native_sha256", "peer_sha256"),
                                map(sha, data))))
    return audit(plan, *data)


class ComparisonTests(unittest.TestCase):
    def test_exact_tolerance_and_no_approval(self):
        p,s,n,b = fixture()
        b["outputs"][1]["value"] = 2
        report = compare(p,s,n,b)
        self.assertTrue(report["within_declared_tolerance"])
        self.assertEqual(report["max_absolute_difference"], 1)
        self.assertFalse(report["approval_asserted"])
        self.assertFalse(report["independent_provider_verified"])
        b["outputs"][1]["value"] = 3
        self.assertFalse(compare(p,s,n,b)["within_declared_tolerance"])

    def test_validity_mismatch_and_unavailable_values(self):
        p,s,n,b = fixture()
        b["outputs"][0].update(state="UNAVAILABLE", value=None)
        self.assertEqual(compare(p,s,n,b)["findings"][0]["reason"], "VALIDITY_MISMATCH")
        for trace in (n,b):
            for row in trace["outputs"]:
                row.update(state="UNAVAILABLE", value=None)
        self.assertEqual(compare(p,s,n,b)["findings"][0]["reason"],
                         "NO_COMPARABLE_VALID_OUTPUTS")

    def test_identity_and_structural_failures(self):
        for mutate in (
            lambda p,s,n,b: p.update(status="ACCEPTED"),
            lambda p,s,n,b: p.update(seed=True),
            lambda p,s,n,b: p.update(peer_provider=p["native_provider"]),
            lambda p,s,n,b: p.update(limitations=[]),
            lambda p,s,n,b: s["inputs"][1].update(tick=11),
            lambda p,s,n,b: s["inputs"][1].update(indicator_request=True),
            lambda p,s,n,b: b.update(configuration="other"),
            lambda p,s,n,b: b["outputs"].pop(),
            lambda p,s,n,b: b["outputs"][1].update(tick=0),
            lambda p,s,n,b: b["outputs"][1].update(value=True),
            lambda p,s,n,b: b["outputs"][1].update(state="UNAVAILABLE"),
        ):
            p,s,n,b = fixture()
            mutate(p,s,n,b)
            with self.assertRaises(ValueError):
                compare(p,s,n,b)
        p,s,n,b = fixture()
        data = [raw(x) for x in (s,n,b)]
        p.update(scenario_sha256=sha(data[0]), native_sha256=sha(data[1]),
                 peer_sha256="0"*64)
        with self.assertRaisesRegex(ValueError, "digest"):
            audit(p,*data)


if __name__ == "__main__":
    unittest.main()
