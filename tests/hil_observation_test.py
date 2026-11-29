"""Synthetic test of the independent-trace evaluator, not HIL evidence."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from hil_observations import evaluate

class Tests(unittest.TestCase):
    def test_oracle(self):
        plan=dict(board="synthetic",firmware_sha256="a"*64,configuration="synthetic",
                  instrument="fixture",clock="fixture",procedure="fixture",
                  max_feedback_ms=10,expected_value=2)
        a={"event":"admitted","time_ms":0}
        d={"event":"link_disconnected","time_ms":1}
        f={"event":"feedback","time_ms":9,"value":2,"quality":"VALID","source":"independent_instrument"}
        self.assertEqual(evaluate(plan,[a,d,f])["verdict"],"PASS")
        self.assertEqual(evaluate(plan,[a,d,{**f,"time_ms":10}])["verdict"],"FAIL")
        self.assertEqual(evaluate(plan,[a,d,{**f,"source":"controller"}])["verdict"],"FAIL")
        self.assertEqual(evaluate(plan,[a,d])["verdict"],"FAIL")
        with self.assertRaises(ValueError):evaluate(plan,[d,a,f])
        self.assertEqual(evaluate(plan,[a,d,f])["firmware_sha256"],"a"*64)
        for digest in ("A"*64,"a"*63,"g"*64,"not-a-digest"):
            with self.subTest(digest=digest),self.assertRaisesRegex(ValueError,"firmware SHA-256"):
                evaluate(dict(plan,firmware_sha256=digest),[a,d,f])
    def test_cli_binds_result_to_firmware_plan_and_trace(self):
        root=Path(__file__).resolve().parents[1]
        plan=dict(board="synthetic",firmware_sha256="b"*64,configuration="synthetic",
                  instrument="fixture",clock="fixture",procedure="fixture",
                  max_feedback_ms=10,expected_value=2)
        events=[{"event":"admitted","time_ms":0},
                {"event":"link_disconnected","time_ms":1},
                {"event":"feedback","time_ms":9,"value":2,"quality":"VALID",
                 "source":"independent_instrument"}]
        with tempfile.TemporaryDirectory() as d:
            work=Path(d);plan_path=work/"plan.json";trace_path=work/"trace.json"
            plan_bytes=json.dumps(plan).encode("utf-8")
            trace_bytes=json.dumps(events).encode("utf-8")
            plan_path.write_bytes(plan_bytes);trace_path.write_bytes(trace_bytes)
            result=subprocess.run([sys.executable,str(root/"tools/hil_observations.py"),
                "--plan",str(plan_path),"--trace",str(trace_path)],
                capture_output=True,text=True,check=False)
        self.assertEqual(result.returncode,0,result.stderr)
        report=json.loads(result.stdout)
        self.assertEqual(report["firmware_sha256"],"b"*64)
        self.assertEqual(report["plan_sha256"],hashlib.sha256(plan_bytes).hexdigest())
        self.assertEqual(report["trace_sha256"],hashlib.sha256(trace_bytes).hexdigest())
    def test_cli_rejects_duplicate_and_nonfinite_json(self):
        root=Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as d:
            work=Path(d);plan_path=work/"plan.json";trace_path=work/"trace.json"
            trace_path.write_text("[]",encoding="utf-8")
            for raw in ('{"board":"first","board":"second"}', '{"board":NaN}'):
                with self.subTest(raw=raw):
                    plan_path.write_text(raw,encoding="utf-8")
                    result=subprocess.run([sys.executable,str(root/"tools/hil_observations.py"),
                        "--plan",str(plan_path),"--trace",str(trace_path)],
                        capture_output=True,text=True,check=False)
                    self.assertNotEqual(result.returncode,0)
                    self.assertIn("JSON",result.stderr)

if __name__=="__main__":
    unittest.main()
