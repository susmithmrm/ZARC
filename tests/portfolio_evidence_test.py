"""Synthetic reference portfolio inventory tests; no real bench evidence."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from portfolio_evidence import audit, CLASSES, PROTOCOLS


def fixture():
    plan=dict(schema=1,status="CANDIDATE_NOT_ACCEPTED",revision="a"*40,
              application_sha256="b"*64,core_sha256="c"*64,
              eligible_additional_isa="isa-b",limitations=["Synthetic fixture only"])
    targets=[]
    for i,kind in enumerate((CLASSES[0],CLASSES[1],CLASSES[2],CLASSES[0])):
        targets.append(dict(id=f"target-{i}",class_=kind,vendor=f"vendor-{i%2}",isa="isa-a" if i==0 else "isa-b",
            medium="PHYSICAL",physical_identity=f"fixture-{i}",manifest_sha256="d"*64,
            application_sha256=plan["application_sha256"],core_sha256=plan["core_sha256"],
            source_diff_scope="TARGET_BSP_PROVIDER_ONLY",engineering_minutes=5,flash_bytes=10,ram_bytes=20,
            no_host_ref="fixture",report_ref="fixture",independent_review_ref="fixture",limitations=["Synthetic"]))
        targets[-1]["class"]=targets[-1].pop("class_")
    sim=copy.deepcopy(targets[0])
    sim.update(id="sim",medium="SIMULATION",physical_identity=None)
    targets.append(sim)
    peers=[dict(id=f"peer-{p}",target="target-0",protocol=p,medium="PHYSICAL",fixture_ref="fixture",
                report_ref="fixture",independent_review_ref="fixture",status="DECLARED_MATCH") for p in PROTOCOLS]
    topologies=[dict(id="topology",kind="ZONAL",controllers=[
        dict(target=f"target-{i}",failure_domain=f"domain-{i}") for i in range(4)],
        equivalent_behavior_ref="fixture",failure_report_ref="fixture",independent_review_ref="fixture")]
    kits=[dict(id="kit",bom_ref="fixture",wiring_ref="fixture",manifest_ref="fixture",footprint_ref="fixture",
               effort_ref="fixture",reproduction_ref="fixture",limitations=["Synthetic"])]
    channels=[dict(id=f"channel-{i}",kit="kit",target="target-0" if i<25 else "sim",
                   contract_sha256="e"*64,interface="fixture",medium="PHYSICAL" if i<25 else "SIMULATION",
                   fixture_ref="fixture",observation_ref="fixture",independent_reproduction_ref="fixture",
                   status="DECLARED_MATCH") for i in range(50)]
    return plan,dict(schema=1,revision=plan["revision"],targets=targets,peers=peers,
                     topologies=topologies,kits=kits,channels=channels)


def compare(plan,doc):
    raw=json.dumps(doc,sort_keys=True).encode("utf-8")
    return audit(dict(plan,portfolio_sha256=hashlib.sha256(raw).hexdigest()),raw)


class PortfolioEvidenceTests(unittest.TestCase):
    def test_synthetic_complete_inventory_never_accepts(self):
        result=compare(*fixture())
        self.assertEqual(len(result["declared_physical_mcu_vendors"]),2)
        self.assertEqual(set(result["declared_physical_classes"]),set(CLASSES))
        self.assertEqual(set(result["declared_physical_peer_protocols"]),set(PROTOCOLS))
        self.assertEqual(len(result["declared_physical_channels"]),25)
        self.assertEqual(len(result["declared_simulated_channels"]),25)
        self.assertEqual(result["declared_topology_candidates"],["topology"])
        self.assertFalse(result["actual_physical_validation_verified"])
        self.assertFalse(result["approval_asserted"])

    def test_missing_evidence_and_common_source_mismatch(self):
        p,d=fixture()
        d["targets"][0]["core_sha256"]="f"*64
        d["channels"].pop()
        d["peers"].pop()
        d["targets"][2]["report_ref"]=None
        result=compare(p,d)
        reasons={x["reason"] for x in result["open_findings"]}
        self.assertTrue({"COMMON_SOURCE_OR_DIFF_SCOPE_MISMATCH","TARGET_CLASS_OPEN",
                         "FOUR_PHYSICAL_CONTROLLER_TOPOLOGY_OPEN","PHYSICAL_PROTOCOL_OPEN",
                         "FIFTY_REPRODUCED_CONFIGURED_CONTRACTS_OPEN"} <= reasons)
        self.assertFalse(result["release_authorized"])

    def test_failure_domains_not_counted_twice(self):
        p,d=fixture()
        d["topologies"][0]["controllers"][1]["failure_domain"]="domain-0"
        self.assertEqual(compare(p,d)["declared_topology_candidates"],[])

    def test_rejects_misclassified_and_duplicate_records(self):
        for mutate in (
            lambda p,d: p.update(status="ACCEPTED"),
            lambda p,d: d["targets"][-1].update(physical_identity="invented"),
            lambda p,d: d["targets"][1].update(physical_identity="fixture-0"),
            lambda p,d: d["channels"][25].update(medium="PHYSICAL"),
            lambda p,d: d["channels"].append(d["channels"][0]),
            lambda p,d: d["peers"][0].update(medium="SIMULATION"),
            lambda p,d: d["topologies"][0]["controllers"].append(d["topologies"][0]["controllers"][0]),
            lambda p,d: d["channels"][0].update(status="UNAVAILABLE"),
            lambda p,d: d["targets"][0].update(flash_bytes=True),
        ):
            p,d=fixture()
            mutate(p,d)
            with self.assertRaises(ValueError):
                compare(p,d)

    def test_empty_inventory_retains_open_findings(self):
        p,d=fixture()
        for k in ("targets","peers","topologies","kits","channels"):
            d[k]=[]
        result=compare(p,d)
        self.assertEqual(result["configured_channels"],0)
        self.assertTrue(result["open_findings"])
        self.assertFalse(result["approval_asserted"])


if __name__=="__main__":
    unittest.main()
