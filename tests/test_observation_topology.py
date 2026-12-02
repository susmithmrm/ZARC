"""Synthetic fixtures verify reconciliation, not actual simulator/physical execution."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from observation_topology import reconcile
from lab_recording import PROVIDER,LIMITATIONS

class Topology(unittest.TestCase):
    def setUp(self):
        self.node={"id":"thermal","provider":PROVIDER,"source_commit":"a"*40,
                   "binary_sha256":"b"*64,"max_receipt_age_ms":20}
        self.topology={"schema":1,"receipt_clock":"caller-logical-ms","nodes":[self.node]}
        self.record={"schema":1,"provider":PROVIDER,"source_commit":"a"*40,"binary_sha256":"b"*64,
                     "controller":"thermal-reference","scenario":"nominal","clock":"logical-ms",
                     "limitations":LIMITATIONS,"qualification_asserted":False,
                     "frames":[{"generation":0,"now_ms":0,"sequence":0,"measured_ms":0,
                                "temperature_mc":20000,"input_quality":1,"simulated_demand_permille":0,"fault":0}]}
        self.report={"node_id":"thermal","received_ms":80,"record":self.record}

    def status(self,reports,now=100):
        return reconcile(self.topology,reports,now)["nodes"][0]

    def test_valid_boundary_and_stale(self):
        self.assertEqual(self.status([self.report])["status"],"SIMULATED")
        stale=self.status([self.report],101)
        self.assertEqual(stale["status"],"STALE_RECEIPT")
        self.assertIsNone(stale["observation"])

    def test_missing_and_unexpected(self):
        self.assertEqual(self.status([])["status"],"UNAVAILABLE")
        r=deepcopy(self.report)
        r["node_id"]="unexpected"
        self.assertEqual([x["status"] for x in reconcile(self.topology,[r],100)["nodes"]],
                         ["UNAVAILABLE","UNEXPECTED"])

    def test_wrong_binary(self):
        r=deepcopy(self.report)
        r["record"]["binary_sha256"]="c"*64
        result=self.status([r])
        self.assertEqual(result["status"],"IDENTITY_MISMATCH")
        self.assertIsNone(result["observation"])

    def test_duplicate_and_future(self):
        with self.assertRaises(ValueError):
            self.status([self.report,self.report])
        with self.assertRaises(ValueError):
            self.status([self.report],79)

if __name__=="__main__":
    unittest.main()
