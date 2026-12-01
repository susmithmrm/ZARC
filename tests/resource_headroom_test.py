# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from resource_headroom import (evaluate, evaluate_files, evaluate_advisory_budget,
                               replay_advisory_jobs, evaluate_distribution_fixture,
                               evaluate_pinned_advisory_results, main)

ARTIFACTS = (b"fixture image", b"fixture map", b"fixture watermarks")


def fixture():
    firmware, link_map, high_water = (hashlib.sha256(raw).hexdigest() for raw in ARTIFACTS)
    return {
        "schema": 1, "profile": "G1-C-LAB", "configuration": "synthetic", "target": "fixture",
        "firmware_sha256": firmware, "linker_map_sha256": link_map,
        "runtime_high_water_sha256": high_water,
        "accounting_assumptions": ["Synthetic disjoint categories; no target evidence."],
        "flash": {"budget_bytes": 1000, "linked_image_bytes": 700, "additional_reserved_bytes": 100},
        "ram": {"budget_bytes": 1000, "static_excluding_stack_pool_bytes": 400,
                "additional_reserved_bytes": 100, "allocated_stack_bytes": 200,
                "allocated_pool_bytes": 100, "observed_stack_high_water_bytes": 199,
                "observed_pool_high_water_bytes": 100},
    }


class ResourceHeadroomTests(unittest.TestCase):
    def test_exact_boundary_and_no_acceptance(self):
        report = evaluate(fixture(), *ARTIFACTS)
        self.assertEqual(report["status"], "RECORDED_NOT_ACCEPTED")
        self.assertEqual(report["flash"]["remaining_bytes"], 200)
        self.assertEqual(report["ram"]["remaining_bytes"], 200)
        self.assertTrue(report["within_declared_allocations"])
        self.assertFalse(report["approval_asserted"])

    def test_one_byte_over_each_limit_and_exceeded_high_water(self):
        for region, field in (("flash", "linked_image_bytes"),
                              ("ram", "static_excluding_stack_pool_bytes")):
            plan = fixture()
            plan[region][field] += 1
            self.assertFalse(evaluate(plan, *ARTIFACTS)["within_declared_allocations"])
        for field in ("observed_stack_high_water_bytes", "observed_pool_high_water_bytes"):
            plan = fixture()
            plan["ram"][field] = 201 if "stack" in field else 101
            self.assertFalse(evaluate(plan, *ARTIFACTS)["within_declared_allocations"])
        plan = fixture()
        plan["flash"]["linked_image_bytes"] = 2000
        self.assertLess(evaluate(plan, *ARTIFACTS)["flash"]["remaining_bytes"], 0)

    def test_malformed_and_nonapplicable_inputs(self):
        for mutate in (
            lambda p: p.update(schema=True),
            lambda p: p.update(profile="native-sim-companion"),
            lambda p: p.update(accounting_assumptions=[]),
            lambda p: p["flash"].update(budget_bytes=0),
            lambda p: p["flash"].update(linked_image_bytes=True),
            lambda p: p["ram"].update(allocated_stack_bytes=-1),
            lambda p: p["ram"].update(allocated_pool_bytes=1.5),
            lambda p: p["ram"].pop("additional_reserved_bytes"),
            lambda p: p["ram"].update(unexpected=1),
            lambda p: p.update(firmware_sha256="0" * 64),
        ):
            plan = copy.deepcopy(fixture())
            mutate(plan)
            with self.assertRaises(ValueError):
                evaluate(plan, *ARTIFACTS)
        with self.assertRaises(ValueError):
            evaluate(fixture(), ARTIFACTS[0], b"", ARTIFACTS[2])

    def test_exact_snapshot_binding(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            paths = [root / name for name in ("plan.json", "image.bin", "link.map", "watermarks.json")]
            raw = json.dumps(fixture()).encode()
            paths[0].write_bytes(raw)
            for path, data in zip(paths[1:], ARTIFACTS):
                path.write_bytes(data)
            report = evaluate_files(*paths)
            self.assertEqual(report["plan_sha256"], hashlib.sha256(raw).hexdigest())
            paths[2].write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "artifact identity mismatch"):
                evaluate_files(*paths)



    def advisory_plan(self):
        return {"schema":1,"status":"CANDIDATE_NOT_ADMITTED","target":"fixture",
                "owner":"fixture-owner","authority":"ADVISORY_ONLY","fallback":"UNAVAILABLE_NO_EFFECT",
                "queue_slots":1,"active_slots":1,"max_job_ticks":10,
                "limits":{"ram_bytes":100,"storage_bytes":100,"execution_ticks":100,"energy_units":100},
                "local_reserved":{"ram_bytes":40,"storage_bytes":40,"execution_ticks":40,"energy_units":40},
                "advisory_fixed":{"ram_bytes":20,"storage_bytes":20,"execution_ticks":20,"energy_units":20},
                "per_job":{"ram_bytes":20,"storage_bytes":20,"execution_ticks":5,"energy_units":20}}

    def test_advisory_budget_exact_boundary_and_scope(self):
        plan = self.advisory_plan()
        result = evaluate_advisory_budget(plan)
        self.assertTrue(result["within_declared_allocations"])
        self.assertEqual(result["remaining"]["ram_bytes"], 0)
        self.assertFalse(result["authority_granted"])
        self.assertFalse(result["measurement_asserted"])
        plan["per_job"]["ram_bytes"] += 1
        self.assertFalse(evaluate_advisory_budget(plan)["within_declared_allocations"])
        with self.assertRaises(ValueError):
            replay_advisory_jobs(plan, [])
        plan = self.advisory_plan()
        plan["authority"] = "CONTROL"
        with self.assertRaises(ValueError):
            evaluate_advisory_budget(plan)

    def test_advisory_replay_capacity_timeout_loss_and_reset(self):
        def event(kind, tick, token=None, deadline=None, epoch=1):
            return dict(kind=kind, tick=tick, token=token, deadline=deadline, epoch=epoch)
        events = [event("SUBMIT",0,1,5), event("AVAILABLE",1),
                  event("SUBMIT",1,2,6), event("SUBMIT",1,3,7),
                  event("SUBMIT",1,4,8), event("START",2,3),
                  event("COMPLETE",2,2), event("START",2,3),
                  event("TICK",7), event("COMPLETE",7,3),
                  event("SUBMIT",7,5,12), event("UNAVAILABLE",8),
                  event("AVAILABLE",9), event("SUBMIT",9,6,14),
                  event("RESET",10,epoch=2), event("SUBMIT",10,1,15,epoch=2)]
        report = replay_advisory_jobs(self.advisory_plan(), events)
        self.assertEqual([x["outcome"] for x in report["outcomes"]],
                         ["PROVIDER_UNAVAILABLE","CANDIDATE_RUNNING","CANDIDATE_QUEUED",
                          "CAPACITY","START_REJECTED","DECLARED_ADVISORY_COMPLETION",
                          "CANDIDATE_RUNNING","TIMEOUT","COMPLETION_REJECTED",
                          "CANDIDATE_RUNNING","PROVIDER_UNAVAILABLE","CANDIDATE_RUNNING",
                          "RESET_UNAVAILABLE","PROVIDER_UNAVAILABLE"])
        self.assertEqual(report["peak_outstanding"],2)
        self.assertEqual(report["pending"],[])
        self.assertFalse(report["provider_execution_asserted"])
        self.assertFalse(report["authority_granted"])
        for bad in (events + [event("TICK",11,epoch=1)],
                    events + [event("SUBMIT",11,1,15,epoch=2)],
                    events + [event("TICK",9,epoch=2)],
                    [event("SUBMIT",0,1,11)]):
            with self.assertRaises(ValueError):
                replay_advisory_jobs(self.advisory_plan(),bad)

    def test_new_submission_does_not_bypass_queued_job(self):
        def event(kind, tick, token=None, deadline=None):
            return dict(kind=kind, tick=tick, token=token, deadline=deadline, epoch=1)
        events = [event("AVAILABLE",0), event("SUBMIT",0,1,10),
                  event("SUBMIT",0,2,10), event("COMPLETE",1,1),
                  event("SUBMIT",1,3,10), event("START",1,2)]
        report = replay_advisory_jobs(self.advisory_plan(), events)
        self.assertEqual([x["outcome"] for x in report["outcomes"]],
                         ["CANDIDATE_RUNNING","CANDIDATE_QUEUED",
                          "DECLARED_ADVISORY_COMPLETION","CAPACITY","CANDIDATE_RUNNING"])

    def test_distribution_monitor_exact_threshold_retention_and_gap(self):
        policy={"window_size":4,"reference_permille":500,"deviation_permille":250,
                "max_window_ticks":3,"max_summaries":2}
        values=[0,1,0,1, 0,0,0,1, 1,1,1,1]
        rows=[{"sequence":i+1,"tick":i,"category":v} for i,v in enumerate(values)]
        report=evaluate_distribution_fixture(policy,rows)
        self.assertEqual([r["status"] for r in report["summaries"]],["DEVIATION","DEVIATION"])
        self.assertEqual([r["high_count"] for r in report["summaries"]],[1,4])
        self.assertFalse(report["model_change_authorized"])
        self.assertFalse(report["actual_detection_latency_measured"])
        self.assertEqual(evaluate_distribution_fixture(policy,rows[:4])["summaries"][0]["status"],"WITHIN")
        late=[dict(r,tick=r["tick"]*2) for r in rows[:4]]
        self.assertEqual(evaluate_distribution_fixture(policy,late)["summaries"][0]["status"],"WINDOW_LATE")
        gap=rows[:2]+rows[3:7]
        self.assertEqual(evaluate_distribution_fixture(policy,gap)["discarded_incomplete_windows"],1)
        with self.assertRaises(ValueError):
            evaluate_distribution_fixture(policy,[rows[0],rows[0]])


    def evaluation_fixture(self):
        plan = {"schema":1,"status":"CANDIDATE_NOT_ADMITTED",
                "provenance_ref":"synthetic provenance","rights_ref":"synthetic declaration",
                "workload":"fixture","target":"simulator fixture","timebase":"fixture ticks",
                "energy_unit":"fixture units","output_unit":"fixed fixture units",
                "repetitions":2,"max_error":2,"max_variant_difference":1,
                "variants":[{"role":r,"artifact_sha256":d*64,"provider":"fixture",
                             "runtime":"v1","precision":"int32"}
                            for r,d in (("REFERENCE","a"),("QUANTIZED","b"),("ACCELERATED","c"))]}
        samples = [{"id":"dev","group":"development","input_sha256":"d"*64,
                    "split":"DEVELOPMENT","condition":"NOMINAL","truth":10}]
        for i,condition in enumerate(("NOMINAL","DEGRADED","OUTSIDE","UNKNOWN")):
            samples.append({"id":"s"+str(i),"group":"g"+str(i),"input_sha256":str(i)*64,
                            "split":"HELD_OUT","condition":condition,
                            "truth":10 if i < 2 else None})
        rows = []
        for sample in samples[1:]:
            for variant in plan["variants"]:
                for repeat in (1,2):
                    usable = sample["truth"] is not None
                    rows.append({"sample":sample["id"],"variant":variant["role"],"repeat":repeat,
                                 "artifact_sha256":variant["artifact_sha256"],
                                 "state":"ADVICE" if usable else "FALLBACK",
                                 "output":(10 if variant["role"] == "REFERENCE" else 11) if usable else None,
                                 "latency_ticks":repeat,"peak_ram_bytes":20,"energy_units":3})
        return plan, {"schema":1,"samples":samples}, {"schema":1,"observations":rows}

    def evaluate_fixture_results(self, plan, data, results):
        dataset_raw = json.dumps(data, sort_keys=True).encode("utf-8")
        results_raw = json.dumps(results, sort_keys=True).encode("utf-8")
        plan = dict(plan, dataset_sha256=hashlib.sha256(dataset_raw).hexdigest(),
                    results_sha256=hashlib.sha256(results_raw).hexdigest())
        return evaluate_pinned_advisory_results(plan, dataset_raw, results_raw)

    def test_pinned_evaluation_metrics_and_exact_tolerance(self):
        result = self.evaluate_fixture_results(*self.evaluation_fixture())
        self.assertTrue(result["within_declared_numerical_criteria"])
        self.assertTrue(result["complete_declared_measurement_inventory"])
        self.assertEqual(result["held_out_samples"],4)
        self.assertEqual(len(result["summaries"]),12)
        row = next(r for r in result["summaries"] if r["variant"]=="QUANTIZED" and r["condition"]=="NOMINAL")
        self.assertEqual(row["absolute_error"]["mean"],[1,1])
        self.assertEqual(row["reference_difference"]["max"],1)
        self.assertEqual(row["latency_ticks"]["mean"],[3,2])
        self.assertEqual(row["latency_ticks"]["sample_variance"],[1,2])
        for name in ("data_rights_verified","model_execution_asserted","measurement_authenticity_asserted",
                     "independent_reproduction_asserted","approval_asserted","authority_granted"):
            self.assertFalse(result[name])

    def test_pinned_evaluation_refuses_leakage_mismatch_and_incomplete_inventory(self):
        for mutate in (
            lambda p,d,r: d["samples"][1].update(group="development"),
            lambda p,d,r: d["samples"][1].update(input_sha256="d"*64),
            lambda p,d,r: d["samples"][4].update(condition="OUTSIDE"),
            lambda p,d,r: r["observations"].pop(),
            lambda p,d,r: r["observations"].__setitem__(1,dict(r["observations"][0])),
            lambda p,d,r: r["observations"][0].update(artifact_sha256="f"*64),
            lambda p,d,r: r["observations"][0].update(repeat=True),
            lambda p,d,r: r["observations"][0].update(state="FALLBACK"),
            lambda p,d,r: p.update(rights_ref=""),
        ):
            p,d,r = self.evaluation_fixture()
            mutate(p,d,r)
            with self.assertRaises(ValueError):
                self.evaluate_fixture_results(p,d,r)
        p,d,r = self.evaluation_fixture()
        raw = json.dumps(d).encode()
        results = json.dumps(r).encode()
        p.update(dataset_sha256="0"*64,results_sha256=hashlib.sha256(results).hexdigest())
        with self.assertRaisesRegex(ValueError,"digest"):
            evaluate_pinned_advisory_results(p,raw,results)

    def test_pinned_evaluation_reports_failed_outcomes_and_missing_metrics(self):
        p,d,r = self.evaluation_fixture()
        next(x for x in r["observations"] if x["sample"]=="s0" and x["variant"]=="QUANTIZED")["output"] = 13
        next(x for x in r["observations"] if x["sample"]=="s1" and x["variant"]=="REFERENCE").update(
            state="UNAVAILABLE",output=None)
        next(x for x in r["observations"] if x["sample"]=="s2").update(state="ADVICE",output=0)
        r["observations"][0]["energy_units"] = None
        report = self.evaluate_fixture_results(p,d,r)
        self.assertFalse(report["within_declared_numerical_criteria"])
        self.assertFalse(report["complete_declared_measurement_inventory"])
        for reason in ("ABSOLUTE_ERROR","VARIANT_DIFFERENCE","IN_DOMAIN_UNAVAILABLE",
                       "REFERENCE_UNAVAILABLE","OUT_OF_DOMAIN_ADVICE"):
            self.assertTrue(any(x.endswith(reason) for x in report["failed_declared_criteria"]))
        self.assertFalse(report["approval_asserted"])

    def test_pinned_evaluation_cli_reports_nonpassing_supplied_results(self):
        import contextlib
        import io
        p,d,r = self.evaluation_fixture()
        with tempfile.TemporaryDirectory() as directory:
            base=Path(directory)
            paths=[base/name for name in ("plan.json","dataset.json","results.json")]
            for index, value in ((1,d),(2,r)):
                paths[index].write_text(json.dumps(value),encoding="utf-8")
            p.update(dataset_sha256=hashlib.sha256(paths[1].read_bytes()).hexdigest(),
                     results_sha256=hashlib.sha256(paths[2].read_bytes()).hexdigest())
            paths[0].write_text(json.dumps(p),encoding="utf-8")
            args=["--evaluation-plan",str(paths[0]),"--dataset",str(paths[1]),
                  "--evaluation-results",str(paths[2])]
            with contextlib.redirect_stdout(io.StringIO()) as output:
                self.assertEqual(main(args),0)
            self.assertFalse(json.loads(output.getvalue())["approval_asserted"])
            r["observations"][0]["latency_ticks"]=None
            paths[2].write_text(json.dumps(r),encoding="utf-8")
            p["results_sha256"]=hashlib.sha256(paths[2].read_bytes()).hexdigest()
            paths[0].write_text(json.dumps(p),encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(args),1)

if __name__ == "__main__":
    unittest.main()
