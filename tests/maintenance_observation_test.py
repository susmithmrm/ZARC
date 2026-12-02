"""Synthetic read-only observation fixture; no service or vehicle connection."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from maintenance_observation import audit


def fixture():
    p=dict(schema=1,status="CANDIDATE_NOT_ACCEPTED",revision="a"*40,configuration="fixture",
           catalog_version="v1",client_profile="synthetic",event_ref="fixture-event",
           inventory=[dict(id="component",kind="INVENTORY",unit="identity"),
                      dict(id="diag",kind="DIAGNOSTIC",unit="state")],
           expected_after={"component":"AVAILABLE","diag":"UNAVAILABLE"},limitations=["synthetic"])
    b=dict(schema=1,revision=p["revision"],configuration=p["configuration"],
           catalog_version=p["catalog_version"],client_profile=p["client_profile"],
           phase="BEFORE",event_ref=p["event_ref"],snapshot_seq=1,
           records=[dict(x,availability="AVAILABLE",value_ref="b"*64,observation_ref="fixture")
                    for x in p["inventory"]],
           history=[dict(seq=1,id="diag",event="OBSERVATION",event_ref="prior",observation_ref="fixture")])
    a=copy.deepcopy(b)
    a.update(phase="AFTER",snapshot_seq=2)
    a["records"][1].update(availability="UNAVAILABLE",value_ref=None,observation_ref=None)
    a["history"].append(dict(seq=2,id="diag",event="MAINTENANCE_RECORDED",
                             event_ref=p["event_ref"],observation_ref="fixture"))
    return p,b,a


def compare(p,b,a):
    raw=[json.dumps(x,sort_keys=True).encode("utf-8") for x in (b,a)]
    return audit(dict(p,before_sha256=hashlib.sha256(raw[0]).hexdigest(),
                      after_sha256=hashlib.sha256(raw[1]).hexdigest()),*raw)


class MaintenanceTests(unittest.TestCase):
    def test_complete_fixture_never_accepts(self):
        r=compare(*fixture())
        self.assertTrue(r["declared_observations_match"])
        self.assertFalse(r["independent_client_verified"])
        self.assertFalse(r["maintenance_execution_verified"])
        self.assertFalse(r["approval_asserted"])

    def test_missing_records_and_history(self):
        p,b,a=fixture()
        a["records"].pop(0)
        a["history"].clear()
        reasons={x["reason"] for x in compare(p,b,a)["open_findings"]}
        self.assertTrue({"MISSING_DISCOVERY_RECORD","PRIOR_HISTORY_MISSING_OR_CHANGED",
                         "MAINTENANCE_PROVENANCE_MISSING"} <= reasons)

    def test_availability_and_backdated_history(self):
        p,b,a=fixture()
        a["records"][1]=copy.deepcopy(b["records"][1])
        b["history"].clear()
        reasons={x["reason"] for x in compare(p,b,a)["open_findings"]}
        self.assertTrue({"AVAILABILITY_MISMATCH","BACKDATED_HISTORY"} <= reasons)

    def test_malformed_and_scope_mismatch(self):
        for mutate in (
            lambda p,b,a: p.update(status="ACCEPTED"),
            lambda p,b,a: a.update(catalog_version="wrong"),
            lambda p,b,a: a.update(snapshot_seq=1),
            lambda p,b,a: a["records"][1].update(value_ref="b"*64),
            lambda p,b,a: a["records"][0].update(unit="wrong"),
            lambda p,b,a: a["records"].append(a["records"][0]),
            lambda p,b,a: a["history"].append(a["history"][0]),
            lambda p,b,a: p["expected_after"].pop("diag"),
            lambda p,b,a: a["records"][0].update(id="unknown"),
        ):
            p,b,a=fixture()
            mutate(p,b,a)
            with self.assertRaises(ValueError):
                compare(p,b,a)


if __name__=="__main__":
    unittest.main()
