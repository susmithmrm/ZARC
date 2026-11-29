import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from verify_evidence import trace_errors,evidence_errors,read_csv,ROOT

class Tests(unittest.TestCase):
    def test_trace(self):
        base, errors=trace_errors(ROOT)
        self.assertEqual(set(base), {row['ID'] for row in read_csv(ROOT / 'docs/architecture/12-Requirements-Verification.csv')})
        self.assertTrue(base)
        self.assertEqual(errors,[])
    def test_fail_closed(self):
        base={"X":{"Verification_ID":"T-X","Method":"HIL","Profiles":"ALL"}}
        commit="a"*40
        with tempfile.TemporaryDirectory() as directory:
            directory=Path(directory)
            config=directory/"manifest.json"
            config.write_text('{"fixture":true}',encoding="utf-8")
            manifest={"configuration":"bench","commit":commit,
                      "manifest_artifact":"manifest.json","manifest_sha256":hashlib.sha256(config.read_bytes()).hexdigest(),
                      "toolchain":"fixture","reviewer":"fixture","approval_record":"fixture","requirements":[]}
            self.assertTrue(evidence_errors(base,manifest,directory,"bench",commit))
            row={"id":"X","verification":"T-X","method":"HIL","applicability":"NOT_APPLICABLE",
                 "rationale":"fixture","reviewer":"fixture","approval":"fixture"}
            manifest["requirements"]=[row]
            self.assertTrue(evidence_errors(base,manifest,directory,"bench",commit))
            raw=directory/"raw.log";raw.write_bytes(b"synthetic evidence for gate unit test only")
            row.update(applicability="APPLICABLE",verdict="PASS",environment="fixture",
                       procedure="fixture",expected="fixture",actual="fixture",artifact="raw.log",
                       sha256=hashlib.sha256(raw.read_bytes()).hexdigest())
            self.assertFalse(evidence_errors(base,manifest,directory,"bench",commit))
            config.write_text("changed",encoding="utf-8")
            self.assertTrue(evidence_errors(base,manifest,directory,"bench",commit))
            config.write_text('{"fixture":true}',encoding="utf-8")
            raw.write_bytes(b"changed")
            self.assertTrue(evidence_errors(base,manifest,directory,"bench",commit))
    def test_not_applicable_requires_nonempty_string_review_fields(self):
        base={"X":{"Verification_ID":"T-X","Method":"HIL","Profiles":"EDGE"}}
        commit="a"*40
        with tempfile.TemporaryDirectory() as d:
            directory=Path(d);config=directory/"manifest.json"
            config.write_text('{"fixture":true}',encoding="utf-8")
            manifest={"configuration":"bench","commit":commit,
                      "manifest_artifact":"manifest.json",
                      "manifest_sha256":hashlib.sha256(config.read_bytes()).hexdigest(),
                      "toolchain":"fixture","reviewer":"fixture","approval_record":"fixture",
                      "requirements":[{"id":"X","verification":"T-X","method":"HIL",
                          "applicability":"NOT_APPLICABLE","rationale":"fixture",
                          "reviewer":"fixture","approval":"fixture"}]}
            self.assertEqual(evidence_errors(base,manifest,directory,"bench",commit),[])
            for field in ("rationale","reviewer","approval"):
                for value in (True,7,["ok"],None,""," "):
                    with self.subTest(field=field,value=value):
                        row=dict(manifest["requirements"][0],**{field:value})
                        invalid=dict(manifest,requirements=[row])
                        self.assertTrue(any("unreviewed exclusion" in error
                            for error in evidence_errors(base,invalid,directory,"bench",commit)))
    def test_evidence_cli_rejects_duplicate_and_nonfinite_json(self):
        with tempfile.TemporaryDirectory() as d:
            evidence=Path(d)/"evidence.json"
            for raw in ('{"configuration":"first","configuration":"second"}',
                        '{"configuration":NaN}'):
                with self.subTest(raw=raw):
                    evidence.write_text(raw,encoding="utf-8")
                    result=subprocess.run([sys.executable,str(ROOT/"tools/verify_evidence.py"),
                        "--evidence",str(evidence),"--configuration","bench","--commit","a"*40],
                        capture_output=True,text=True,check=False)
                    self.assertEqual(result.returncode,1)
                    self.assertIn("JSON",result.stdout)

if __name__=="__main__":
    unittest.main()
