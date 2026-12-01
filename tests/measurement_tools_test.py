import csv
from contextlib import redirect_stderr, redirect_stdout
import hashlib
import io
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path
import unittest
from unittest import mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
import change_impact as change_impact_tool
import wp01_source_inventory
from timing_evidence import (evaluate_cycles,evaluate_transport,evaluate_profile,validate_profile_plan,
                             evaluate_timestamps,validate_timestamp_plan,evaluate_evidence,
                             _trace_rows,TRACE_HEADERS,PROFILE_METRICS)
from change_impact import impact,dependency_changes,validate_dependency_reviews,main as change_impact_main
class Tests(unittest.TestCase):
    def test_cycles(self):
        rows=[dict(release_us=i*10,start_us=i*10,completion_us=i*10+3) for i in range(4)]
        self.assertEqual(evaluate_cycles(rows,10,8,40)["verdict"],"PASS")
        self.assertEqual(evaluate_cycles(rows,10,8,50)["verdict"],"FAIL")
        self.assertEqual(evaluate_cycles(rows[:1]+rows[2:],10,8,40)["gaps"],1)
        rows[1]["completion_us"]=18
        self.assertEqual(evaluate_cycles(rows,10,8,40)["verdict"],"FAIL")
    def test_transport(self):
        rows=[dict(sent_us=i*1000,received_us=i*1000+100,tx_wire_bytes=10,rx_wire_bytes=10) for i in range(4)]
        result=evaluate_transport(rows,200,10000,1000000,10,100,4)
        self.assertEqual(result["verdict"],"PASS")
        self.assertEqual(result["max_tx_permille"],40)
        self.assertEqual(evaluate_transport(rows,100,10000,1000000,10,100,4)["verdict"],"FAIL")
        self.assertEqual(evaluate_transport(rows,200,10000,1000000,10,30,4)["verdict"],"FAIL")
    def test_profile_measurements_have_no_universal_pass_threshold(self):
        row=dict(profile="native-sim-edge",boot_ms=12.5,latency_us=140,jitter_us=8,
                 ram_bytes=4096,flash_bytes=16384,cpu_permille=725,power_mw=0)
        report=evaluate_profile([row],"native-sim-edge")
        self.assertEqual(report["verdict"],"RECORDED")
        self.assertEqual(report["metrics"]["boot_ms"]["maximum"],12.5)
        self.assertIn("no universal threshold",report["scope"])
        self.assertEqual(evaluate_profile([dict(row,boot_ms=1e30)],"native-sim-edge")["verdict"],"RECORDED")
    def test_profile_measurements_reject_invalid_or_mixed_samples(self):
        row=dict(profile="native-sim-edge",boot_ms=12,latency_us=140,jitter_us=8,
                 ram_bytes=4096,flash_bytes=16384,cpu_permille=725,power_mw=1)
        with self.assertRaises(ValueError):evaluate_profile([dict(row,power_mw=-1)],"native-sim-edge")
        with self.assertRaises(ValueError):evaluate_profile([dict(row,ram_bytes=1.5)],"native-sim-edge")
        with self.assertRaises(ValueError):evaluate_profile([dict(row,profile="other")],"native-sim-edge")
        with self.assertRaises(ValueError):evaluate_profile([],"native-sim-edge")
    def test_profile_mean_is_stable_and_finite_at_float_limit(self):
        limit=sys.float_info.max
        row=dict(profile="native-sim-edge",**{key:limit for key in PROFILE_METRICS})
        report=evaluate_profile([row,row,row],"native-sim-edge")
        for key in PROFILE_METRICS:
            with self.subTest(metric=key):
                mean=report["metrics"][key]["mean"]
                self.assertTrue(math.isfinite(mean))
                self.assertEqual(mean,limit)
        json.dumps(report,allow_nan=False)
    @staticmethod
    def profile_plan(**overrides):
        plan=dict(profile="synthetic-profile",firmware_sha256="a"*64,toolchain="synthetic-toolchain",
            hardware_assumptions=["synthetic hardware fixture"],
            staffing_assumptions=["synthetic staffing fixture"],
            limitations=["synthetic measurements only"])
        plan.update(overrides)
        return plan
    def test_profile_plan_requires_caller_supplied_metadata(self):
        self.assertIsNone(validate_profile_plan(self.profile_plan()))
        for key in ("hardware_assumptions","staffing_assumptions","limitations"):
            for invalid in (None,[],[" "]):
                with self.subTest(key=key,invalid=invalid):
                    with self.assertRaisesRegex(ValueError,key):
                        validate_profile_plan(self.profile_plan(**{key:invalid}))
            with self.subTest(key=key,invalid="not a list"):
                with self.assertRaisesRegex(ValueError,key):
                    validate_profile_plan(self.profile_plan(**{key:"not a list"}))
        for missing in ("profile","toolchain","firmware_sha256"):
            plan=self.profile_plan();del plan[missing]
            with self.subTest(missing=missing),self.assertRaises(ValueError):
                validate_profile_plan(plan)
    def test_profile_plan_single_entry_metadata_is_valid_boundary(self):
        plan=self.profile_plan(hardware_assumptions=["synthetic"],
            staffing_assumptions=["synthetic"],limitations=["synthetic"])
        self.assertIsNone(validate_profile_plan(plan))
    def test_trace_header_sets_and_row_widths_are_exact(self):
        for kind,fields in TRACE_HEADERS.items():
            with self.subTest(kind=kind):
                snapshot=(",".join(reversed(fields))+"\n"+
                          ",".join(["1"]*len(fields))+"\n").encode("utf-8")
                self.assertEqual(len(list(_trace_rows(snapshot,kind))),1)
        fields=TRACE_HEADERS["profile"]
        valid_header=",".join(fields)
        invalid={
            "duplicate":valid_header+",boot_ms\n"+",".join(["1"]*(len(fields)+1))+"\n",
            "missing":",".join(fields[:-1])+"\n"+",".join(["1"]*(len(fields)-1))+"\n",
            "extra":valid_header+",unexpected\n"+",".join(["1"]*(len(fields)+1))+"\n",
            "excess row":valid_header+"\n"+",".join(["1"]*(len(fields)+1))+"\n",
            "short row":valid_header+"\n"+",".join(["1"]*(len(fields)-1))+"\n",
        }
        for name,text in invalid.items():
            with self.subTest(shape=name),self.assertRaises(ValueError):
                list(_trace_rows(text.encode("utf-8"),"profile"))
    def test_evaluation_hashes_the_same_single_plan_and_trace_snapshots(self):
        plan=self.profile_plan(configuration="edge-lab",board="native_sim/native/64",
            clock="monotonic",instrument="simulator",procedure="scenario-1")
        plan_snapshot=json.dumps(plan).encode("utf-8")
        fields=TRACE_HEADERS["profile"]
        trace_snapshot=(",".join(fields)+"\n"+plan["profile"]+",1,1,1,1,1,1,1\n").encode("utf-8")
        with tempfile.TemporaryDirectory() as d:
            work=Path(d);plan_path=work/"plan.json";trace_path=work/"trace.csv"
            plan_path.write_bytes(plan_snapshot);trace_path.write_bytes(trace_snapshot)
            with mock.patch("timing_evidence.read_bytes",
                            side_effect=[plan_snapshot,trace_snapshot]) as reader:
                result=evaluate_evidence("profile",plan_path,trace_path)
            self.assertEqual(reader.call_args_list,[mock.call(plan_path),mock.call(trace_path)])
        self.assertEqual(result["plan_sha256"],hashlib.sha256(plan_snapshot).hexdigest())
        self.assertEqual(result["trace_sha256"],hashlib.sha256(trace_snapshot).hexdigest())
    def test_measurement_plan_json_is_strict(self):
        with tempfile.TemporaryDirectory() as d:
            work=Path(d);plan=work/"plan.json";trace=work/"trace.csv"
            trace.write_text(",".join(TRACE_HEADERS["profile"])+"\n",encoding="utf-8")
            for raw in ('{"configuration":"first","configuration":"second"}',
                        '{"configuration":NaN}'):
                with self.subTest(raw=raw):
                    plan.write_text(raw,encoding="utf-8")
                    with self.assertRaises(ValueError):
                        evaluate_evidence("profile",plan,trace)
    def test_profile_cli_records_raw_trace_and_configuration(self):
        root=Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as d:
            work=Path(d);plan=work/"plan.json";trace=work/"profile.csv"
            plan.write_text(json.dumps(dict(configuration="edge-lab",board="native_sim/native/64",
                profile="native-sim-edge",firmware_sha256="a"*64,toolchain="gcc-15",
                clock="monotonic",instrument="simulator",procedure="scenario-1",
                hardware_assumptions=["synthetic simulator fixture"],
                staffing_assumptions=["synthetic test staffing"],
                limitations=["synthetic trace; not a physical benchmark"])),encoding="utf-8")
            with trace.open("w",newline="",encoding="utf-8") as f:
                writer=csv.DictWriter(f,fieldnames=["profile","boot_ms","latency_us","jitter_us",
                    "ram_bytes","flash_bytes","cpu_permille","power_mw"])
                writer.writeheader();writer.writerow(dict(profile="native-sim-edge",boot_ms=12,
                    latency_us=100,jitter_us=4,ram_bytes=4096,flash_bytes=16384,
                    cpu_permille=300,power_mw=0))
            plan_bytes=plan.read_bytes();trace_bytes=trace.read_bytes()
            result=subprocess.run([sys.executable,str(root/"tools/timing_evidence.py"),"profile",
                "--plan",str(plan),"--trace",str(trace)],capture_output=True,text=True,check=False)
        self.assertEqual(result.returncode,0,result.stderr)
        report=json.loads(result.stdout)
        self.assertEqual(report["verdict"],"RECORDED")
        self.assertEqual(report["profile"],"native-sim-edge")
        self.assertEqual(report["metrics"]["power_mw"]["unit"],"mW")
        self.assertEqual(len(report["trace_sha256"]),64)
        self.assertEqual(report["plan_sha256"],hashlib.sha256(plan_bytes).hexdigest())
        self.assertEqual(report["trace_sha256"],hashlib.sha256(trace_bytes).hexdigest())
        self.assertEqual(report["hardware_assumptions"],["synthetic simulator fixture"])
        self.assertEqual(report["staffing_assumptions"],["synthetic test staffing"])
        self.assertEqual(report["limitations"],["synthetic trace; not a physical benchmark"])
        self.assertFalse(report["approval_asserted"])
        self.assertIn("approval claim",report["scope"])
    @staticmethod
    def timestamp_plan(**overrides):
        plan=dict(configuration="synthetic-timer-fixture",board="synthetic-board",
            clock="caller-supplied timer",instrument="synthetic external counter",
            procedure="synthetic paired capture",timer_accuracy_us=1,
            capture_sync_uncertainty_us=2,allocated_jitter_us=3,
            clock_epochs_required=2,minimum_samples_per_event_per_epoch=1,
            capture_method="paired edge capture",clock_transition_method="explicit epoch label")
        plan.update(overrides)
        return plan
    @staticmethod
    def timestamp_rows():
        return [
            dict(clock_epoch=0,event="acquisition",scheduled_us=100,external_us=101,
                 timer_error_us=1,capture_sync_error_us=-2),
            dict(clock_epoch=0,event="output",scheduled_us=200,external_us=198,
                 timer_error_us=-1,capture_sync_error_us=2),
            dict(clock_epoch=1,event="acquisition",scheduled_us=300,external_us=303,
                 timer_error_us=0,capture_sync_error_us=1),
            dict(clock_epoch=1,event="output",scheduled_us=400,external_us=398,
                 timer_error_us=1,capture_sync_error_us=-2)]
    def test_timestamp_plan_requires_explicit_allocations_and_transition_coverage(self):
        self.assertIsNone(validate_timestamp_plan(self.timestamp_plan()))
        for key in ("timer_accuracy_us","capture_sync_uncertainty_us","allocated_jitter_us"):
            for value in (-1,True,1.0,None):
                with self.subTest(key=key,value=value),self.assertRaisesRegex(ValueError,key):
                    validate_timestamp_plan(self.timestamp_plan(**{key:value}))
        for key,value in (("clock_epochs_required",1),("clock_epochs_required",True),
                          ("minimum_samples_per_event_per_epoch",0),
                          ("minimum_samples_per_event_per_epoch",True),
                          ("capture_method"," "),("clock_transition_method",None)):
            with self.subTest(key=key,value=value),self.assertRaises(ValueError):
                validate_timestamp_plan(self.timestamp_plan(**{key:value}))
        for key in ("configuration","board","clock","instrument","procedure"):
            plan=self.timestamp_plan();del plan[key]
            with self.subTest(missing=key),self.assertRaisesRegex(ValueError,key):
                validate_timestamp_plan(plan)
    def test_timestamp_measurements_check_accuracy_sync_jitter_and_clock_epochs(self):
        report=evaluate_timestamps(self.timestamp_rows(),self.timestamp_plan())
        self.assertEqual(report["verdict"],"RECORDED")
        self.assertTrue(report["within_allocations"])
        self.assertEqual(report["clock_epochs"],[0,1])
        self.assertEqual(report["samples_by_epoch"],{0:{"acquisition":1,"output":1},
                                                       1:{"acquisition":1,"output":1}})
        self.assertEqual(report["observed_max_timer_error_us"],1)
        self.assertEqual(report["observed_max_capture_sync_error_us"],2)
        self.assertEqual(report["observed_max_jitter_us"],3)
        self.assertFalse(report["approval_asserted"])
        zero_plan=self.timestamp_plan(timer_accuracy_us=0,capture_sync_uncertainty_us=0,
                                      allocated_jitter_us=0)
        zero_rows=self.timestamp_rows()
        for row in zero_rows:
            row["external_us"]=row["scheduled_us"]
            row["timer_error_us"]=0
            row["capture_sync_error_us"]=0
        self.assertTrue(evaluate_timestamps(zero_rows,zero_plan)["within_allocations"])
        rows=self.timestamp_rows()
        rows[0]["timer_error_us"]=-2
        rows[1]["capture_sync_error_us"]=3
        rows[2]["external_us"]=304
        failed=evaluate_timestamps(rows,self.timestamp_plan())
        self.assertFalse(failed["within_allocations"])
        self.assertEqual(failed["violations"],{"timer_accuracy":1,
            "capture_synchronization":1,"allocated_jitter":1})
    def test_timestamp_measurements_reject_bad_order_epoch_and_coverage(self):
        rows=self.timestamp_rows()
        with self.assertRaisesRegex(ValueError,"external timestamps must increase"):
            evaluate_timestamps([rows[0],dict(rows[1],external_us=100),*rows[2:]],self.timestamp_plan())
        with self.assertRaisesRegex(ValueError,"scheduled timestamps must not decrease"):
            evaluate_timestamps([rows[0],dict(rows[1],scheduled_us=99),*rows[2:]],self.timestamp_plan())
        with self.assertRaisesRegex(ValueError,"contiguous and ordered"):
            evaluate_timestamps([rows[0],rows[1],dict(rows[2],clock_epoch=2),rows[3]],self.timestamp_plan())
        with self.assertRaisesRegex(ValueError,"invalid event"):
            evaluate_timestamps([dict(rows[0],event="heartbeat"),*rows[1:]],self.timestamp_plan())
        with self.assertRaisesRegex(ValueError,"invalid event"):
            evaluate_timestamps([dict(rows[0],event=[]),*rows[1:]],self.timestamp_plan())
        with self.assertRaisesRegex(ValueError,"insufficient output samples"):
            evaluate_timestamps([rows[0],rows[2],rows[3]],self.timestamp_plan())
        with self.assertRaisesRegex(ValueError,"timestamp trace has no measurements"):
            evaluate_timestamps([],self.timestamp_plan())
        with self.assertRaisesRegex(ValueError,"invalid scheduled_us"):
            evaluate_timestamps([dict(rows[0],scheduled_us=True),*rows[1:]],self.timestamp_plan())
        with self.assertRaisesRegex(ValueError,"negative external_us"):
            evaluate_timestamps([dict(rows[0],external_us=-1),*rows[1:]],self.timestamp_plan())
    def test_timestamps_require_paired_acquisition_before_output_per_epoch(self):
        for epoch in (0,1):
            with self.subTest(epoch=epoch):
                rows=self.timestamp_rows()
                first=epoch*2
                rows[first]["event"],rows[first+1]["event"]="output","acquisition"
                with self.assertRaisesRegex(ValueError,"preceding paired acquisition"):
                    evaluate_timestamps(rows,self.timestamp_plan())
        rows=self.timestamp_rows()
        rows.append(dict(rows[2],scheduled_us=500,external_us=503))
        with self.assertRaisesRegex(ValueError,"unpaired acquisition/output"):
            evaluate_timestamps(rows,self.timestamp_plan())
    def test_timestamp_cli_hashes_external_trace_and_fails_outside_allocation(self):
        root=Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as d:
            work=Path(d);plan_path=work/"plan.json";trace_path=work/"timestamps.csv"
            plan=self.timestamp_plan()
            plan_path.write_text(json.dumps(plan),encoding="utf-8")
            fields=["clock_epoch","event","scheduled_us","external_us","timer_error_us","capture_sync_error_us"]
            with trace_path.open("w",newline="",encoding="utf-8") as f:
                writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(self.timestamp_rows())
            plan_bytes=plan_path.read_bytes();trace_bytes=trace_path.read_bytes()
            result=subprocess.run([sys.executable,str(root/"tools/timing_evidence.py"),"timestamps",
                "--plan",str(plan_path),"--trace",str(trace_path)],capture_output=True,text=True,check=False)
        self.assertEqual(result.returncode,0,result.stderr)
        report=json.loads(result.stdout)
        self.assertTrue(report["within_allocations"])
        self.assertEqual(report["plan_sha256"],hashlib.sha256(plan_bytes).hexdigest())
        self.assertEqual(report["trace_sha256"],hashlib.sha256(trace_bytes).hexdigest())
        self.assertFalse(report["approval_asserted"])
        bad_rows=self.timestamp_rows();bad_rows[-1]["timer_error_us"]=2
        with tempfile.TemporaryDirectory() as d:
            work=Path(d);plan_path=work/"plan.json";trace_path=work/"timestamps.csv"
            plan_path.write_text(json.dumps(self.timestamp_plan()),encoding="utf-8")
            with trace_path.open("w",newline="",encoding="utf-8") as f:
                writer=csv.DictWriter(f,fieldnames=["clock_epoch","event","scheduled_us","external_us","timer_error_us","capture_sync_error_us"])
                writer.writeheader();writer.writerows(bad_rows)
            result=subprocess.run([sys.executable,str(root/"tools/timing_evidence.py"),"timestamps",
                "--plan",str(plan_path),"--trace",str(trace_path)],capture_output=True,text=True,check=False)
        self.assertEqual(result.returncode,1)
        self.assertFalse(json.loads(result.stdout)["within_allocations"])
    def test_change(self):
        rows=[dict(Requirement="A",Candidate_code="src/a.c",Candidate_tests="tests/a.c"),
              dict(Requirement="B",Candidate_code="src/b.c",Candidate_tests="tests/b.c")]
        self.assertEqual(impact(rows,["src/a.c"])["direct"],["A"])
        self.assertEqual(impact(rows,["new.c"])["review_scope"],["A","B"])
        self.assertEqual(impact(rows,[])["compatibility"],"REVIEW_REQUIRED")

    def test_change_impact_uses_both_committed_trace_revisions(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            git=lambda *args: change_impact_tool.git_output(root,*args,text=True).strip()
            git("init","-q")
            (root/"docs/architecture").mkdir(parents=True)
            (root/"src").mkdir()
            baseline=root/change_impact_tool.BASELINE_PATH
            trace=root/change_impact_tool.TRACE_PATH
            source=root/"src/a.c"
            baseline.write_text("ID\nA\nB\nC\n",encoding="utf-8")
            def write_trace(a,b):
                trace.write_text("Requirement,Candidate_code,Candidate_tests\n"
                                 f"A,{a},\nB,{b},\nC,,\n",encoding="utf-8")
            def commit(message):
                git("add","--all")
                git("-c","user.name=Fixture","-c","user.email=fixture@example.invalid",
                    "-c","commit.gpgsign=false","commit","-qm",message)
                return git("rev-parse","HEAD")
            write_trace("src/a.c","")
            source.write_text("first\n",encoding="utf-8")
            base=commit("base fixture")
            write_trace("","src/a.c")
            source.write_text("second\n",encoding="utf-8")
            head=commit("head fixture")
            baseline.write_text("invalid working baseline\n",encoding="utf-8")
            trace.write_text("invalid working trace\n",encoding="utf-8")
            out=io.StringIO();err=io.StringIO()
            with mock.patch.object(change_impact_tool,"ROOT",root),redirect_stdout(out),redirect_stderr(err):
                code=change_impact_main(["--base",base,"--head",head])
            self.assertEqual(code,0,err.getvalue())
            result=json.loads(out.getvalue())
            self.assertEqual(result["direct"],["A","B"])
            self.assertEqual(result["review_scope"],["A","B","C"])
            self.assertEqual(result["trace_revisions"],{"base":base,"head":head})
            self.assertEqual(result["compatibility"],"REVIEW_REQUIRED")

    @staticmethod
    def dep(name,version="1",source="https://example.invalid/repo",revision="a"*40,license="MIT"):
        return dict(name=name,version=version,source=source,revision=revision,license=license)

    @staticmethod
    def review(change,**overrides):
        record={k:change[k] for k in ("name","change","before","after")}
        record.update(compatibility="ACCEPTED",support="ACCEPTED",license="ACCEPTED",
                      reviewer="reviewer",evidence_reference="evidence/123",decision="ACCEPTED")
        record.update(overrides)
        return record

    def test_dependency_delta_detects_add_remove_version_and_license_changes(self):
        before=[self.dep("remove"),self.dep("version"),self.dep("license")]
        after=[self.dep("add"),self.dep("version","2"),self.dep("license",license="BSD-3-Clause")]
        changes=dependency_changes(before,after)
        self.assertEqual({(c["name"],c["change"]) for c in changes},
                         {("add","ADDED"),("remove","REMOVED"),
                          ("version","UPDATED"),("license","UPDATED")})
        self.assertEqual(dependency_changes(before,before),[])
        source_delta=dependency_changes([self.dep("source")],
            [self.dep("source",source="https://example.invalid/other")])
        revision_delta=dependency_changes([self.dep("revision")],
            [self.dep("revision",revision="b"*40)])
        self.assertEqual(source_delta[0]["change"],"UPDATED")
        self.assertEqual(revision_delta[0]["change"],"UPDATED")

    def test_dependency_inventory_rejects_duplicate_and_incomplete_records(self):
        with self.assertRaisesRegex(ValueError,"duplicate"):
            dependency_changes([self.dep("dup"),self.dep(" dup ")],[])
        with self.assertRaisesRegex(ValueError,"missing license"):
            dependency_changes([], [{k:v for k,v in self.dep("bad").items() if k!="license"}])
        with self.assertRaisesRegex(ValueError,"missing revision"):
            dependency_changes([self.dep("bad",revision="")],[])

    def test_dependency_reviews_fail_closed_for_unapproved_inventory(self):
        changes=dependency_changes([], [self.dep("new")])
        errors,report=validate_dependency_reviews(changes,[self.review(changes[0])],"CANDIDATE")
        self.assertTrue(any("approved dependency inventory" in e for e in errors))
        self.assertEqual(report["gate_status"],"BLOCKED")
        self.assertFalse(report["approval_asserted"])

    def test_dependency_reviews_require_one_matching_complete_acceptance(self):
        changes=dependency_changes([self.dep("old")],[self.dep("old","2")])
        complete=self.review(changes[0])
        errors,report=validate_dependency_reviews(changes,[complete],"APPROVED")
        self.assertEqual(errors,[])
        self.assertEqual(report["gate_status"],"REVIEW_RECORDS_COMPLETE")
        self.assertFalse(report["approval_asserted"])
        self.assertFalse(report["release_authorized"])
        for reviews in ([],[complete,complete],
                        [dict(complete,compatibility="REJECTED")],
                        [dict(complete,support="REJECTED")],
                        [dict(complete,license="REJECTED")],
                        [dict(complete,before=self.dep("old","0"))],
                        [dict(complete,evidence_reference="")]):
            errors,report=validate_dependency_reviews(changes,reviews,"APPROVED")
            self.assertTrue(errors)
            self.assertEqual(report["gate_status"],"BLOCKED")

    def test_no_dependency_change_needs_no_review_record(self):
        errors,report=validate_dependency_reviews([],[],"INCOMPLETE")
        self.assertEqual(errors,[])
        self.assertEqual(report["gate_status"],"NO_DEPENDENCY_CHANGE")
        errors,_=validate_dependency_reviews([], [self.review({"name":"orphan","change":"ADDED",
            "before":None,"after":self.dep("orphan")})],"APPROVED")
        self.assertTrue(errors)

    def test_dependency_change_cli_blocks_candidate_inventory(self):
        root=Path(__file__).resolve().parents[1]
        change={"name":"new","change":"ADDED","before":None,"after":self.dep("new")}
        with tempfile.TemporaryDirectory() as d:
            work=Path(d)
            before=work/"before.json";after=work/"after.json";reviews=work/"reviews.json"
            before.write_text("[]",encoding="utf-8")
            after.write_text(json.dumps([self.dep("new")]),encoding="utf-8")
            reviews.write_text(json.dumps([self.review(change)]),encoding="utf-8")
            result=subprocess.run([sys.executable,str(root/"tools/change_impact.py"),
                "--base","HEAD","--dependency-before",str(before),"--dependency-after",str(after),
                "--dependency-reviews",str(reviews),"--dependency-inventory-status","CANDIDATE"],
                capture_output=True,text=True,check=False)
            accepted=subprocess.run([sys.executable,str(root/"tools/change_impact.py"),
                "--base","HEAD","--dependency-before",str(before),"--dependency-after",str(after),
                "--dependency-reviews",str(reviews),"--dependency-inventory-status","APPROVED"],
                capture_output=True,text=True,check=False)
        self.assertEqual(result.returncode,1)
        report=json.loads(result.stdout)
        self.assertEqual(report["dependency_review"]["gate_status"],"BLOCKED")
        self.assertFalse(report["dependency_review"]["approval_asserted"])
        self.assertEqual(accepted.returncode,0,accepted.stderr)
        approved_report=json.loads(accepted.stdout)
        self.assertEqual(approved_report["dependency_review"]["gate_status"],"REVIEW_RECORDS_COMPLETE")
        self.assertFalse(approved_report["dependency_review"]["approval_asserted"])
        self.assertFalse(approved_report["dependency_review"]["release_authorized"])

    def test_dependency_change_cli_rejects_duplicate_and_nonfinite_json(self):
        root=Path(__file__).resolve().parents[1]
        record=json.dumps(self.dep("new"))
        cases=(("["+record[:-1]+',"version":"2"}]',"duplicate JSON field"),
               ("["+record[:-1]+',"extension_note":NaN}]',"nonfinite JSON number"))
        with tempfile.TemporaryDirectory() as d:
            work=Path(d);before=work/"before.json";after=work/"after.json";reviews=work/"reviews.json"
            before.write_text("[]",encoding="utf-8");reviews.write_text("[]",encoding="utf-8")
            for raw,message in cases:
                with self.subTest(message=message):
                    after.write_text(raw,encoding="utf-8")
                    result=subprocess.run([sys.executable,str(root/"tools/change_impact.py"),
                        "--base","HEAD","--dependency-before",str(before),"--dependency-after",str(after),
                        "--dependency-reviews",str(reviews),"--dependency-inventory-status","APPROVED"],
                        capture_output=True,text=True,check=False,timeout=30)
                    self.assertNotEqual(result.returncode,0)
                    self.assertEqual(result.stdout,"")
                    self.assertIn(message,result.stderr)

    def test_dependency_change_cli_fails_closed_on_subprocess_limits(self):
        for message in ("subprocess timed out: git","subprocess output exceeds limit: git"):
            with self.subTest(message=message):
                stdout=io.StringIO();stderr=io.StringIO()
                with mock.patch.object(change_impact_tool,"git_output",side_effect=ValueError(message)), \
                        redirect_stdout(stdout),redirect_stderr(stderr):
                    code=change_impact_main(["--base","HEAD"])
                self.assertEqual(code,2)
                self.assertEqual(stdout.getvalue(),"")
                self.assertIn(message,stderr.getvalue())


class SourceInventoryTests(unittest.TestCase):
    @staticmethod
    def make_root(work,catalog='{"components":[]}'):
        root=work/"root";real=root/"docs/realization";real.mkdir(parents=True)
        (real/"component-catalog.json").write_text(catalog,encoding="utf-8")
        (real/"LOGICAL-BASELINE.json").write_text('{"baseline":"architecture-v1.0.0"}',encoding="utf-8")
        return root

    @staticmethod
    def invoke(root,output):
        stdout=io.StringIO();stderr=io.StringIO()
        argv=["wp01_source_inventory.py","--out",str(output)]
        with mock.patch.object(wp01_source_inventory,"ROOT",root), \
                mock.patch.object(sys,"argv",argv),redirect_stdout(stdout),redirect_stderr(stderr):
            code=wp01_source_inventory.main()
        return code,stdout.getvalue(),stderr.getvalue()

    def test_cli_rejects_duplicate_and_nonfinite_json_without_replacing_output(self):
        cases=(('{"components":[],"components":[]}',"duplicate JSON field"),
               ('{"components":[],"extension_note":Infinity}',"nonfinite JSON number"))
        for catalog,message in cases:
            with self.subTest(message=message),tempfile.TemporaryDirectory() as d:
                work=Path(d);root=self.make_root(work,catalog);output=work/"inventory.json"
                output.write_bytes(b"previous")
                code,stdout,stderr=self.invoke(root,output)
                self.assertEqual(code,2)
                self.assertEqual(stdout,"")
                self.assertIn(message,stderr)
                self.assertEqual(output.read_bytes(),b"previous")

    def test_atomic_output_failure_preserves_previous_inventory(self):
        with tempfile.TemporaryDirectory() as d:
            work=Path(d);root=self.make_root(work);output=work/"inventory.json"
            output.write_bytes(b"previous")
            tree=b"100644 blob "+b"b"*40+b"\ttools/example.py\0"
            with mock.patch.object(wp01_source_inventory,"checked_output",
                                   side_effect=["a"*40+"\n",tree]), \
                    mock.patch("evidence_io.os.replace",side_effect=OSError("replace failed")):
                code,stdout,stderr=self.invoke(root,output)
            self.assertEqual(code,2)
            self.assertEqual(stdout,"")
            self.assertIn("replace failed",stderr)
            self.assertEqual(output.read_bytes(),b"previous")
            self.assertEqual(list(work.glob("inventory.json.*.tmp")),[])

    def test_cli_fails_closed_on_subprocess_limits(self):
        for message in ("subprocess timed out: git","subprocess output exceeds limit: git"):
            with self.subTest(message=message),tempfile.TemporaryDirectory() as d:
                work=Path(d);root=self.make_root(work);output=work/"inventory.json"
                output.write_bytes(b"previous")
                with mock.patch.object(wp01_source_inventory,"checked_output",side_effect=ValueError(message)):
                    code,stdout,stderr=self.invoke(root,output)
                self.assertEqual(code,2)
                self.assertEqual(stdout,"")
                self.assertIn(message,stderr)
                self.assertEqual(output.read_bytes(),b"previous")


if __name__=="__main__":unittest.main()
