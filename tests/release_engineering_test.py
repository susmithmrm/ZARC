import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from build_evidence import file_record, is_build_artifact, source_record, tracked_source_clean
from architecture_build_probe import capture
from evidence_io import (atomic_write, checked_output, dumps, loads, read_bytes,
                         sha256_file)
from patch_uart_emulator import main as patch_uart_main, patch as patch_uart
from supplier_admission import (validate, validate_api_lifecycle, upgrade_is_compatible,
                                validate_migration_plan, MIGRATION_STAGES, MIGRATION_STOP,
                                validate_roadmap_review, validate_advisory_artifact,
                                evaluate_advisory_fixture, validate_advisory_change,
                                evaluate_rollout_fixture, evaluate_model_recovery_fixture,
                                evaluate_storage_shutdown_fixture, validate_factory_unit_fixture,
                                replay_export_fixture)

class Tests(unittest.TestCase):
    def test_hash_and_scope(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            p=root/"artifact"; p.write_bytes(b"abc")
            self.assertEqual(file_record(root,p)["sha256"],hashlib.sha256(b"abc").hexdigest())
            self.assertEqual(file_record(root,p)["path"],"artifact")
            with self.assertRaises(ValueError):
                file_record(root/"subdirectory",p)
    def test_build_graph_and_archive_are_inventory_inputs(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for name in ("build.ninja","app/libapp.a","generated/zarc_manifest.h","unrelated.txt"):
                path=root/name
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes(b"fixture")
                self.assertEqual(is_build_artifact(path),name!="unrelated.txt")

    def test_build_probe_uses_checkout_git_identity_and_confines_build(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            build=root/"build/companion"
            build.mkdir(parents=True)
            (build/".config").write_text('CONFIG_ZARC_REFERENCE_PROFILE="companion"\n',encoding="utf-8")
            for name in ("zephyr.dts","zephyr.map","zephyr.elf"):
                (build/name).write_bytes(b"fixture")
            def output(command,**kwargs):
                if "rev-parse" in command:
                    return "a"*40+"\n"
                if "nm" in command:
                    return "0000 0004 B commands\n"
                return "section bytes\n"
            with mock.patch("architecture_build_probe.checked_output",side_effect=output):
                record=capture(root,build)
            self.assertEqual(record["commit"],"a"*40)
            self.assertEqual(record["artifacts"][0]["path"],"build/companion/.config")
            with self.assertRaisesRegex(ValueError,"inside the checkout"):
                capture(root,Path(d).parent/"outside")

    def test_build_probe_rejects_escaping_config_symlink(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as outside:
            root=Path(d).resolve();build=root/"build/companion";build.mkdir(parents=True)
            config=build/".config"
            config.write_text('CONFIG_ZARC_REFERENCE_PROFILE="companion"\n',encoding="utf-8")
            target=Path(outside).resolve()/".config"
            original=Path.resolve
            def resolve(path,*args,**kwargs):
                return target if path==config else original(path,*args,**kwargs)
            with mock.patch.object(Path,"resolve",resolve):
                with self.assertRaisesRegex(ValueError,"escapes confined root"):
                    capture(root,build)

    def test_strict_json_and_bounded_reads(self):
        for raw in ('{"a":1,"a":2}','{"a":NaN}','{"a":Infinity}','{"a":1e999}'):
            with self.subTest(raw=raw),self.assertRaises(ValueError):
                loads(raw)
        for value in (float("nan"),float("inf"),float("-inf")):
            with self.subTest(value=value),self.assertRaises(ValueError):
                dumps({"value":value})
        with tempfile.TemporaryDirectory() as d:
            artifact=Path(d)/"artifact";artifact.write_bytes(b"abc")
            self.assertEqual(read_bytes(artifact),b"abc")
            self.assertEqual(sha256_file(artifact),hashlib.sha256(b"abc").hexdigest())
            with self.assertRaisesRegex(ValueError,"size limit"):
                read_bytes(artifact,limit=2)
            with self.assertRaisesRegex(ValueError,"size limit"):
                sha256_file(artifact,limit=2)
            for limit in (-1, True, 1.5):
                with self.subTest(limit=limit),self.assertRaisesRegex(ValueError,"invalid artifact size limit"):
                    read_bytes(artifact,limit=limit)
                with self.subTest(hash_limit=limit),self.assertRaisesRegex(ValueError,"invalid artifact size limit"):
                    sha256_file(artifact,limit=limit)

    def test_atomic_write_preserves_previous_file_and_cleans_temporary(self):
        with tempfile.TemporaryDirectory() as d:
            artifact=Path(d)/"artifact";artifact.write_bytes(b"previous")
            with mock.patch("evidence_io.os.replace",side_effect=OSError("replace failed")):
                with self.assertRaisesRegex(OSError,"replace failed"):
                    atomic_write(artifact,b"next")
            self.assertEqual(artifact.read_bytes(),b"previous")
            self.assertEqual(list(Path(d).glob("artifact.*.tmp")),[])
            atomic_write(artifact,b"next")
            self.assertEqual(artifact.read_bytes(),b"next")

    def test_checked_output_bounds_timeout_output_and_failures(self):
        self.assertEqual(checked_output([sys.executable,"-c",
            "import sys;sys.stdout.buffer.write(sys.stdin.buffer.read())"],input_data=b"input"),b"input")
        with self.assertRaises(subprocess.CalledProcessError) as failure:
            checked_output([sys.executable,"-c",
                "import sys;sys.stderr.buffer.write(b'bad');sys.exit(3)"])
        self.assertEqual(failure.exception.returncode,3)
        self.assertEqual(failure.exception.stderr,b"bad")
        with self.assertRaisesRegex(ValueError,"timed out"):
            checked_output([sys.executable,"-c","import time;time.sleep(5)"],timeout=0.2)
        with self.assertRaisesRegex(ValueError,"output exceeds limit"):
            checked_output([sys.executable,"-c",
                "import sys;sys.stdout.buffer.write(b'x'*4096)"],max_output=1024)

    def test_tracked_source_clean_does_not_trust_filters_or_index_flags(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);env=os.environ.copy()
            env.update({"GIT_CONFIG_COUNT":"1","GIT_CONFIG_KEY_0":"safe.directory",
                        "GIT_CONFIG_VALUE_0":str(root)})
            git=["git","-C",str(root)]
            def run(*args):
                return subprocess.run(git+list(args),check=True,env=env,
                                      capture_output=True).stdout
            run("init","--quiet");run("config","user.name","ZARC test")
            run("config","user.email","zarc-test@example.invalid")
            run("config","commit.gpgsign","false")
            (root/".gitattributes").write_text("* text=auto eol=lf\n",encoding="ascii")
            source=root/"source.txt";canonical=b"VALUE=OK\n"
            source.write_bytes(canonical)
            binary=root/"binary.dat";binary.write_bytes(b"\0abc")
            run("add",".gitattributes","source.txt","binary.dat")
            run("commit","--quiet","-m","fixture")
            self.assertTrue(tracked_source_clean(root))
            source.write_bytes(canonical.replace(b"\n",b"\r\n"))
            self.assertTrue(tracked_source_clean(root))
            source.write_bytes(b"VALUE=CHANGED\n")
            self.assertFalse(tracked_source_clean(root))
            binary.write_bytes(b"\0abd")
            self.assertFalse(tracked_source_clean(root))
            binary.write_bytes(b"\0abc");source.write_bytes(canonical)
            for flag in ("--assume-unchanged","--skip-worktree"):
                run("update-index",flag,"source.txt")
                self.assertFalse(tracked_source_clean(root))
                run("update-index","--no-"+flag[2:],"source.txt")
            source.write_bytes(b"VALUE=STAGED\n");run("add","source.txt")
            source.write_bytes(canonical)
            self.assertFalse(tracked_source_clean(root))
            run("reset","--quiet","HEAD","--","source.txt")
            self.assertTrue(tracked_source_clean(root))
            run("config","filter.zarc.test.clean","tr a-z A-Z")
            run("config","filter.zarc.test.required","true")
            (root/".gitattributes").write_text(
                "* text=auto eol=lf\nsource.txt filter=zarc.test\n",encoding="ascii")
            run("add",".gitattributes","source.txt");run("commit","--quiet","-m","filter")
            self.assertTrue(tracked_source_clean(root))
            source.write_bytes(b"value=ok\n")
            self.assertFalse(tracked_source_clean(root))

    def test_source_symlink_is_inventoried_without_following_target(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            with mock.patch.object(Path,"is_symlink",return_value=True),mock.patch(
                    "build_evidence.os.readlink",return_value="../outside"):
                record=source_record(root,"link")
            self.assertEqual(record["path"],"link")
            self.assertEqual(record["bytes"],len(b"../outside"))
            self.assertEqual(record["sha256"],hashlib.sha256(b"../outside").hexdigest())

    @staticmethod
    def uart_fixture():
        return ("static void uart_emul_rx_stop(void) {\n"
                "\tuint8_t *rx_buf = NULL;\n"
                "\trx_buf = data->rx_buf;\n"
                "\tuart_emul_post_event(dev, &rx_buf_released_event);\n"
                "\tuart_emul_simple_event(dev, UART_RX_DISABLED);\n"
                "}\n"
                "static void uart_emul_async_rx_disable_handler(void) {}\n")

    def test_uart_patch_is_context_checked_and_confined(self):
        fixture=self.uart_fixture();changed=patch_uart(fixture)
        self.assertIn("uint8_t *rx_buf_next = NULL;",changed)
        self.assertEqual(changed.count("rx_buf_released_event.data.rx_buf.buf = rx_buf_next;"),1)
        crlf=fixture.replace("\n","\r\n")
        self.assertEqual(patch_uart(crlf),changed.replace("\n","\r\n"))
        with self.assertRaises(ValueError):
            patch_uart(fixture.replace("rx_buf = data->rx_buf;","rx_buf = other;"))
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as outside:
            root=Path(d).resolve();path=root/"drivers/serial/uart_emul.c"
            path.parent.mkdir(parents=True);path.write_text(fixture,encoding="utf-8")
            source_newline="\r\n" if b"\r\n" in path.read_bytes() else "\n"
            self.assertEqual(patch_uart_main([str(root)]),0)
            self.assertEqual(path.read_bytes(),changed.replace("\n",source_newline).encode("utf-8"))
            target=Path(outside).resolve()/"uart_emul.c";original=Path.resolve
            def resolve(candidate,*args,**kwargs):
                return target if candidate==path else original(candidate,*args,**kwargs)
            with mock.patch.object(Path,"resolve",resolve),mock.patch("sys.stderr"):
                with self.assertRaises(SystemExit) as failure:
                    patch_uart_main([str(root)])
            self.assertEqual(failure.exception.code,2)

    def test_supplier(self):
        record={k:"fixture" for k in ("supplier","component","version","maintainer","support_policy",
            "change_policy","license","api_contract","resource_budget","limitations","evidence_reference")}
        record.update(revision="a"*40,status="CANDIDATE",dependencies=[],api_lifecycle={
            "supported_versions":["1.0","2.0","3.0"],
            "deprecated_versions":["1.0"],
            "compatible_upgrades":[["1.0","2.0"],["2.0","3.0"]]})
        self.assertEqual(validate(record),[])
        record["status"]="SUPPORTED"
        self.assertTrue(validate(record))
        record["status"]="CANDIDATE"
        record["dependencies"]=[{"name":"test","version":"1"}]
        self.assertTrue(validate(record))
    def test_supplier_normalizes_dependency_names_before_duplicate_detection(self):
        record={k:"fixture" for k in ("supplier","component","version","maintainer","support_policy",
            "change_policy","license","api_contract","resource_budget","limitations","evidence_reference")}
        record.update(revision="a"*40,status="CANDIDATE",api_lifecycle={
            "supported_versions":["1.0"],"deprecated_versions":[],
            "compatible_upgrades":[]})
        dependency={"name":" dup ","version":"1","license":"MIT","review_reference":"review-1"}
        record["dependencies"]=[dependency]
        self.assertEqual(validate(record),[])
        record["dependencies"].append(dict(dependency,name="dup"))
        self.assertTrue(any("duplicate dependency name" in error
                            for error in validate(record)))
    def test_supplier_cli_rejects_duplicate_json_fields(self):
        root=Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as d:
            submission=Path(d)/"submission.json"
            submission.write_text('{"status":"CANDIDATE","status":"SUPPORTED"}',encoding="utf-8")
            result=subprocess.run([sys.executable,str(root/"tools/supplier_admission.py"),
                str(submission)],capture_output=True,text=True,check=False)
        self.assertNotEqual(result.returncode,0)
        self.assertIn("duplicate JSON field",result.stderr)

    def test_api_lifecycle_requires_closed_exact_version_declarations(self):
        valid={"supported_versions":["v1","v2","v3"],
               "deprecated_versions":["v1"],
               "compatible_upgrades":[["v1","v2"],["v2","v3"]]}
        self.assertTrue(validate_api_lifecycle(valid))
        self.assertTrue(upgrade_is_compatible(valid,"v1","v2"))
        self.assertFalse(upgrade_is_compatible(valid,"v2","v1"))
        self.assertFalse(upgrade_is_compatible(valid,"v3","v4"))
        self.assertFalse(upgrade_is_compatible(valid," ","v2"))
        invalid=[
            {"supported_versions":["v1","v1"],"deprecated_versions":[],"compatible_upgrades":[]},
            {"supported_versions":["v1"],"deprecated_versions":["v2"],"compatible_upgrades":[]},
            {"supported_versions":["v1"],"deprecated_versions":[],"compatible_upgrades":[["v1","v2"]]},
            {"supported_versions":["v1","v2"],"deprecated_versions":["v2"],"compatible_upgrades":[["v1","v2"]]},
            {"supported_versions":["v1","v2"],"deprecated_versions":[],"compatible_upgrades":[["v1","v2"],["v1","v2"]]},
            {"supported_versions":["v1","v2"],"deprecated_versions":[],"compatible_upgrades":[["v1","v1"]]},
            {"supported_versions":[True],"deprecated_versions":[],"compatible_upgrades":[]},
            {"supported_versions":["v1"],"deprecated_versions":[],"compatible_upgrades":[],"latest":"v1"},
        ]
        for policy in invalid:
            with self.subTest(policy=policy),self.assertRaises(ValueError):
                validate_api_lifecycle(policy)
        record={k:"fixture" for k in ("supplier","component","version","maintainer","support_policy",
            "change_policy","license","api_contract","resource_budget","limitations","evidence_reference")}
        record.update(revision="a"*40,status="CANDIDATE",dependencies=[])
        self.assertTrue(any("API lifecycle policy" in issue for issue in validate(record)))


    def migration_fixture(self):
        original={"revision":"a"*40,"configuration":"reference","application":"benign fixture",
                  "peer_contract":"fixture-v1"}
        candidate=dict(original,revision="b"*40,configuration="candidate")
        return {"schema":1,"status":"CANDIDATE_NOT_ADMITTED","scope":"offline benign fixture",
                "original":original,"candidate":candidate,
                "inputs":[{"format":fmt,"state":"OPEN","reference":None,"sha256":None,
                           "disposition":"independent input unavailable"}
                          for fmt in ("DBC","LDF","ARXML")],
                "stages":[{"name":name,"state":"PLANNED","expected":"defined fixture result",
                           "evidence_required":"independent review and raw results"}
                          for name in MIGRATION_STAGES],
                "stop_conditions":sorted(MIGRATION_STOP),
                "fallback":{"revision":original["revision"],"configuration":original["configuration"],
                            "procedure_ref":"planned fallback","verification_required":"peer and local behavior"}}

    def test_migration_plan_tracks_missing_inputs_without_acceptance(self):
        plan=self.migration_fixture()
        report=validate_migration_plan(plan)
        self.assertEqual(report["missing_inputs"],["ARXML","DBC","LDF"])
        self.assertFalse(report["approval_asserted"])
        self.assertFalse(report["execution_asserted"])
        plan["inputs"][0].update(state="DECLARED_AUTHORIZED",reference="synthetic fixture",
                                sha256="c"*64)
        self.assertEqual(validate_migration_plan(plan)["missing_inputs"],["ARXML","LDF"])

    def test_migration_plan_rejects_unsupported_claims_and_missing_fallback(self):
        for mutate in (
            lambda p: p.update(status="ACCEPTED"),
            lambda p: p["candidate"].update(peer_contract="different"),
            lambda p: p["inputs"][0].update(state="DECLARED_AUTHORIZED"),
            lambda p: p["inputs"][0].update(format="LDF"),
            lambda p: p["stages"][0].update(state="PASSED"),
            lambda p: p["stages"].reverse(),
            lambda p: p["stop_conditions"].pop(),
            lambda p: p["fallback"].update(revision="b"*40),
            lambda p: p["fallback"].update(verification_required=""),
        ):
            plan=self.migration_fixture()
            mutate(plan)
            with self.subTest(plan=plan),self.assertRaises(ValueError):
                validate_migration_plan(plan)


    def roadmap_fixture(self):
        return {"schema":1,"status":"CANDIDATE_NOT_ACCEPTED",
                "review_date":"2026-12-01","owner":"fixture",
                "cadence":["QUARTERLY","ANNUAL","BEFORE_MAJOR_CHANGE"],
                "confidential_roadmaps":"UNAVAILABLE",
                "comparisons":[{"id":category,"category":category,
                                "source":"https://example.org/public","version":"fixture",
                                "access_date":"2026-12-01","owner":"fixture",
                                "trace":["ZARC-SUP-015"],"status":"OPEN",
                                "evidence":"synthetic public source reference",
                                "migration_limits":"not established","disposition":"review pending"}
                               for category in ("AUTOSAR_CLASSIC","ALTERNATIVE","INDUSTRY_DIRECTION")]}

    def test_roadmap_review_rejects_equivalence_without_evidence(self):
        report=validate_roadmap_review(self.roadmap_fixture())
        self.assertEqual(report["comparisons"],3)
        self.assertFalse(report["approval_asserted"])
        self.assertFalse(report["equivalence_asserted"])
        for mutate in (
            lambda p: p.update(status="ACCEPTED"),
            lambda p: p.update(confidential_roadmaps="REVIEWED"),
            lambda p: p["comparisons"].pop(),
            lambda p: p["comparisons"][0].update(status="EQUIVALENT"),
            lambda p: p["comparisons"][0].update(access_date="2026-12-02"),
            lambda p: p["comparisons"][0].update(trace=[]),
            lambda p: p["comparisons"][0].update(source="http://example.org"),
            lambda p: p["comparisons"][0].update(migration_limits=""),
        ):
            plan=self.roadmap_fixture()
            mutate(plan)
            with self.subTest(plan=plan),self.assertRaises(ValueError):
                validate_roadmap_review(plan)


    def advisory_fixture(self):
        import copy
        artifact = b"benign synthetic fixture, not a model"
        meta = {"provider":"fixture-provider","model":"fixture","revision":2,
                "digest":hashlib.sha256(artifact).hexdigest(),"schema":"fixture-v1",
                "preprocessing":"fixture-pre-v1","runtime":"fixture-runtime-v1",
                "precision":"int32","operation":"READ_ONLY_ADVISORY","shape":[2],
                "unit":"fixture-unit","source":"fixture-source","timebase":"fixture-ticks"}
        policy = {"now":20,"epoch":1,"max_age":10,"min_value":-100,"max_value":100,
                  "min_confidence":750,"max_validity":10}
        sample = {"source":meta["source"],"sequence":3,"tick":10,"timebase":meta["timebase"],
                  "unit":meta["unit"],"preprocessing":meta["preprocessing"],"quality":"VALID",
                  "values":[-100,100],"epoch":1,"job":7}
        advice = {"identity":copy.deepcopy(meta),"epoch":1,"job":7,"input_sequence":3,
                  "produced":15,"valid_from":15,"valid_until":25,"confidence_permille":750,
                  "kind":"ADVISORY_ONLY","value":12}
        return meta,artifact,copy.deepcopy(meta),policy,sample,advice

    def test_advisory_artifact_contract_and_input_quality(self):
        args=self.advisory_fixture()
        self.assertEqual(validate_advisory_artifact(*args[:3]),args[0])
        for key,value in (("shape",[3]),("shape",[True]),("revision",3),
                          ("operation","ACTUATE"),("digest","a"*64),("runtime","other")):
            meta,artifact,expected,*_=self.advisory_fixture()
            meta[key]=value
            with self.subTest(key=key,value=value),self.assertRaises(ValueError):
                validate_advisory_artifact(meta,artifact,expected)
        with self.assertRaises(ValueError):
            validate_advisory_artifact(args[0],b"wrong bytes",args[2])
        for key,value,status in (("tick",9,"INPUT_STALE"),("tick",21,"INPUT_INVALID"),
                                 ("values",[101,0],"INPUT_INVALID"),
                                 ("values",[True,0],"INPUT_INVALID"),
                                 ("preprocessing","old","INPUT_INVALID"),
                                 ("quality","FAULT","INPUT_INVALID"),
                                 ("unit","wrong","INPUT_INVALID"),
                                 ("epoch",2,"INPUT_INVALID")):
            args=self.advisory_fixture()
            args[4][key]=value
            result=evaluate_advisory_fixture(*args)
            self.assertEqual(result["status"],status)
            self.assertIsNone(result["advisory_value"])
        args=self.advisory_fixture()
        del args[4]["source"]
        self.assertEqual(evaluate_advisory_fixture(*args)["status"],"INPUT_INVALID")

    def test_advisory_output_is_never_physical_state(self):
        result=evaluate_advisory_fixture(*self.advisory_fixture())
        self.assertEqual(result["status"],"CANDIDATE_ADVICE_ONLY")
        self.assertEqual(result["advisory_value"],12)
        self.assertFalse(result["physical_state_confirmed"])
        self.assertFalse(result["authority_granted"])
        for key,value,status in (("confidence_permille",749,"ADVICE_LOW_CONFIDENCE"),
                                 ("valid_until",19,"ADVICE_EXPIRED_OR_NOT_YET_VALID"),
                                 ("epoch",2,"ADVICE_INVALID"),
                                 ("job",8,"ADVICE_INVALID"),
                                 ("input_sequence",4,"ADVICE_INVALID"),
                                 ("kind","CONTROL","ADVICE_INVALID"),
                                 ("value",101,"ADVICE_INVALID")):
            args=self.advisory_fixture()
            args[5][key]=value
            result=evaluate_advisory_fixture(*args)
            self.assertEqual(result["status"],status)
            self.assertIsNone(result["advisory_value"])
            self.assertFalse(result["authority_granted"])
        args=self.advisory_fixture()
        args[5]["identity"]["revision"]=1
        self.assertEqual(evaluate_advisory_fixture(*args)["status"],"ADVICE_INVALID")
        args=self.advisory_fixture()
        del args[5]["identity"]
        self.assertEqual(evaluate_advisory_fixture(*args)["status"],"ADVICE_UNAVAILABLE")
        args=self.advisory_fixture()
        args[3]["epoch"]=2
        args[4]["epoch"]=2
        self.assertEqual(evaluate_advisory_fixture(*args)["status"],"ADVICE_INVALID")

    def test_advisory_change_requires_evaluation_and_review_identity(self):
        previous={"model":"fixture","revision":1,"digest":"a"*64}
        candidate={"model":"fixture","revision":2,"digest":"b"*64}
        evaluation={"identity":dict(candidate),"result":"DECLARED_EVALUATED",
                    "evidence_ref":"synthetic evaluation"}
        review={"identity":dict(candidate),
                "evaluation_digest":hashlib.sha256(dumps(evaluation,sort_keys=True).encode("utf-8")).hexdigest(),
                "review_ref":"synthetic review","disposition":"DECLARED_REVIEW_FOR_ADMISSION"}
        result=validate_advisory_change(previous,candidate,evaluation,review)
        self.assertFalse(result["approval_asserted"])
        self.assertFalse(result["deployment_authorized"])
        self.assertFalse(result["online_learning_authorized"])
        for bad in (dict(evaluation,result="NOT_RUN"),dict(evaluation,identity=previous),
                    dict(evaluation,evidence_ref=""),dict(evaluation,evidence_ref="changed")):
            with self.assertRaises(ValueError):
                validate_advisory_change(previous,candidate,bad,review)
        with self.assertRaises(ValueError):
            validate_advisory_change(previous,candidate,evaluation,dict(review,review_ref=""))
        with self.assertRaises(ValueError):
            validate_advisory_change(previous,candidate,evaluation,dict(review,disposition="APPROVED"))


    def rollout_fixture(self):
        plan = {"schema":1,"status":"CANDIDATE_NOT_ADMITTED",
                "stop_policy":"PAUSE_ON_ANY_UNCERTAINTY",
                "nodes":[{"id":"base","original":"a1","target":"a2"},
                         {"id":"dependent","original":"b1","target":"b2"}],
                "dependencies":[{"dependent":"dependent","prerequisite":"base",
                                 "compatible_pairs":[["b1","a1"],["b1","a2"],["b2","a2"]]}]}
        observed = [{"id":"base","state":"STAGED","observed_version":"a1","health":"HEALTHY"},
                    {"id":"dependent","state":"STAGED","observed_version":"b1","health":"HEALTHY"}]
        return plan,observed

    def test_rollout_stages_dependencies_and_preserves_observed_state(self):
        plan,observed = self.rollout_fixture()
        report = evaluate_rollout_fixture(plan,observed)
        self.assertEqual(report["eligible_for_review"],["base"])
        self.assertFalse(report["deployment_authorized"])
        self.assertEqual(report["observations"],observed)
        observed[0].update(state="INSTALLED",observed_version="a2")
        self.assertEqual(evaluate_rollout_fixture(plan,observed)["eligible_for_review"],["dependent"])
        observed[1].update(state="INSTALLED",observed_version="b2")
        self.assertEqual(evaluate_rollout_fixture(plan,observed)["status"],"COMPLETE_OBSERVED")
        plan,observed = self.rollout_fixture()
        observed[0]["state"] = "PLANNED"
        self.assertEqual(evaluate_rollout_fixture(plan,observed)["eligible_for_review"],[])

    def test_rollout_pauses_on_missing_failed_interrupted_recovered_and_mixed_incompatible(self):
        for state,version,health in (("UNAVAILABLE",None,"UNKNOWN"),
                ("FAILED","a1","FAILED"),("INTERRUPTED",None,"UNKNOWN"),
                ("RECOVERED","a1","HEALTHY")):
            plan,observed=self.rollout_fixture()
            observed[0].update(state=state,observed_version=version,health=health)
            result=evaluate_rollout_fixture(plan,observed)
            self.assertEqual(result["status"],"PAUSED")
            self.assertEqual(result["eligible_for_review"],[])
            self.assertEqual(result["observations"][0]["observed_version"],version)
        plan,observed=self.rollout_fixture()
        plan["dependencies"][0]["compatible_pairs"].remove(["b1","a2"])
        self.assertEqual(evaluate_rollout_fixture(plan,observed)["status"],"PAUSED")
        observed[0].update(state="INSTALLED",observed_version="a2")
        self.assertEqual(evaluate_rollout_fixture(plan,observed)["status"],"PAUSED")
        plan,observed=self.rollout_fixture()
        observed[0].update(state="INSTALLED",observed_version="a1")
        with self.assertRaises(ValueError):
            evaluate_rollout_fixture(plan,observed)
        plan,observed=self.rollout_fixture()
        plan["dependencies"].append({"dependent":"base","prerequisite":"dependent",
                                       "compatible_pairs":[["a1","b1"],["a2","b2"]]})
        with self.assertRaisesRegex(ValueError,"cyclic"):
            evaluate_rollout_fixture(plan,observed)

    def test_model_recovery_proposes_only_exact_compatible_prior_or_disabled(self):
        plan={"status":"CANDIDATE_NOT_ADMITTED","firmware":"f"*64,
              "last_accepted":{"model":"fixture","revision":1,"digest":"a"*64,"firmwares":["f"*64]},
              "candidate":{"model":"fixture","revision":2,"digest":"b"*64,"firmwares":["f"*64]},
              "observed_digest":"b"*64,"activation":"INTERRUPTED",
              "fallback_policy":"EXACT_LAST_ACCEPTED_OR_DISABLED"}
        report=evaluate_model_recovery_fixture(plan)
        self.assertEqual(report["proposed_digest"],"a"*64)
        self.assertEqual(report["observed_digest"],"b"*64)
        self.assertFalse(report["actual_recovery_asserted"])
        self.assertFalse(report["deployment_authorized"])
        plan["observed_digest"]="a"*64
        plan["activation"]="RESTARTED_UNCONFIRMED"
        self.assertTrue(evaluate_model_recovery_fixture(plan)["observed_state_matches_proposal"])
        plan["firmware"]="c"*64
        self.assertIsNone(evaluate_model_recovery_fixture(plan)["proposed_digest"])
        plan["last_accepted"]=None
        self.assertEqual(evaluate_model_recovery_fixture(plan)["status"],"DISABLED_CANDIDATE_FOR_REVIEW")
        plan["fallback_policy"]="ANY_OLDER_REVISION"
        with self.assertRaises(ValueError):
            evaluate_model_recovery_fixture(plan)


    def test_storage_shutdown_budget_missing_notice_and_unknown_recovery(self):
        plan={"status":"CANDIDATE_NOT_ADMITTED","min_hold_ticks":10,"reserved_ticks":2,
              "max_write_ticks":5,"max_bytes":64,"fallback":"RETAIN_LAST_VERIFIED_OR_UNKNOWN"}
        obs={"notification_tick":100,"now":103,"requested_bytes":64,
             "declared_write_ticks":5,"last_verified_digest":"a"*64}
        report=evaluate_storage_shutdown_fixture(plan,obs)
        self.assertEqual(report["status"],"BOUNDED_WORK_CANDIDATE_FOR_REVIEW")
        self.assertEqual(report["remaining_declared_ticks"],5)
        self.assertFalse(report["write_authorized"])
        for bad in (dict(obs,now=104),dict(obs,notification_tick=None),
                    dict(obs,notification_tick=104),dict(obs,requested_bytes=65),
                    dict(obs,declared_write_ticks=6)):
            self.assertEqual(evaluate_storage_shutdown_fixture(plan,bad)["status"],"RECOVERY_ONLY")
        self.assertEqual(evaluate_storage_shutdown_fixture(plan,dict(obs,last_verified_digest=None))[
            "fallback_state"],"UNKNOWN")
        with self.assertRaises(ValueError):
            evaluate_storage_shutdown_fixture(dict(plan,reserved_ticks=6),obs)

    def test_factory_record_requires_exact_identity_unique_serial_and_all_tests(self):
        plan={"status":"CANDIDATE_NOT_ADMITTED","product":"fixture","firmware":"a"*64,
              "configuration":"b"*64,"mandatory_tests":{"boot":1,"sample":2},"retention_ticks":10}
        row={"serial":"fixture_01","product":"fixture","firmware":"a"*64,"configuration":"b"*64,
             "created_tick":10,"results":[{"test":"boot","revision":1,"verdict":"PASS",
                                            "evidence_digest":"c"*64},
                                           {"test":"sample","revision":2,"verdict":"PASS",
                                            "evidence_digest":"d"*64}]}
        report=validate_factory_unit_fixture(plan,row,[])
        self.assertTrue(report["declared_tests_complete"])
        self.assertFalse(report["approval_asserted"])
        self.assertEqual(report["retention_until_tick"],20)
        self.assertEqual(validate_factory_unit_fixture(plan,dict(row,results=row["results"][:1]),[])[
            "incomplete_or_failed"],["sample"])
        bad=dict(row,results=[row["results"][0],dict(row["results"][1],verdict="FAIL")])
        self.assertFalse(validate_factory_unit_fixture(plan,bad,[])["declared_tests_complete"])
        for record,prior in ((row,["fixture_01"]),(dict(row,firmware="c"*64),[]),
                             (dict(row,results=[dict(row["results"][0],revision=2)]),[])):
            with self.assertRaises(ValueError):
                validate_factory_unit_fixture(plan,record,prior)

    def test_export_fixture_scope_pressure_delayed_restart_expiry_and_delete(self):
        policy={"status":"CANDIDATE_NOT_ADMITTED","owner":"fixture_owner","purpose":"fixture_review",
                "reader":"fixture_reader","controllers":["a"],"fields":["fixture_sample"],
                "capacity":1,"max_age":3,"retention_ticks":10}
        def report(seq,epoch=1,tick=1,**kwargs):
            row=dict(controller="a",field="fixture_sample",epoch=epoch,sequence=seq,
                     sample_tick=tick,quality="VALID",value=10,installed=None,configuration="a"*64)
            row.update(kwargs)
            return row
        def offer(tick,row):
            return dict(kind="OFFER",tick=tick,reader=None,purpose=None,report=row)
        def op(kind,tick,reader="fixture_reader",purpose="fixture_review"):
            return dict(kind=kind,tick=tick,reader=reader,purpose=purpose,report=None)
        events=[offer(1,report(1,field="not_allowed")),offer(1,report(1)),
                offer(2,report(2)),op("READ",2,reader="other"),op("READ",5),
                offer(5,report(1)),offer(5,report(3,tick=5)),
                offer(6,report(1,epoch=2,tick=6)),op("READ",6),
                offer(6,report(2,epoch=2,tick=6)),op("TICK",16,None,None),
                op("READ",16),offer(16,report(3,epoch=2,tick=16)),op("DELETE",16),op("READ",16)]
        result=replay_export_fixture(policy,events)
        self.assertEqual([x["status"] for x in result["outcomes"]],
                         ["OUT_OF_SCOPE","RETAINED","CAPACITY_DROP_NEW","OUT_OF_SCOPE",
                          "SYNTHETIC_EXPORT","DELAYED_OR_DUPLICATE","RETAINED","RETAINED",
                          "SYNTHETIC_EXPORT","RETAINED","EXPIRY_CHECKED","UNAVAILABLE",
                          "RETAINED","DELETED_FIXTURE_BUFFER","UNAVAILABLE"])
        first=result["outcomes"][4]["report"]
        self.assertEqual(first["quality"],"STALE")
        self.assertIsNone(first["value"])
        self.assertIsNone(first["installed"])
        self.assertEqual(result["outcomes"][8]["report"]["epoch"],2)
        self.assertEqual(result["expired_count"],1)
        self.assertFalse(result["privacy_approval_asserted"])
        self.assertFalse(result["installed_state_inferred"])
        with self.assertRaises(ValueError):
            replay_export_fixture(dict(policy,fields=["private_data"]),[])
        with self.assertRaises(ValueError):
            replay_export_fixture(policy,[offer(1,report(1,quality="UNKNOWN"))])

if __name__=="__main__":
    unittest.main()
