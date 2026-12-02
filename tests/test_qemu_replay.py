"""Synthetic negative fixtures for log ingestion, not QEMU evidence."""
import json
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from qemu_replay import BOARD,TEST,select_run,compare_log
from reference_lab import run
from lab_recording import SCENARIOS

BINARY=Path(sys.argv.pop(1))

class QemuReplay(unittest.TestCase):
    def test_select_success(self):
        suite={"name":TEST,"platform":BOARD,"status":"passed",
               "testcases":[{"status":"passed"}]}
        self.assertEqual(select_run({"testsuites":[suite]}),suite)
        qualified=dict(suite,platform="qemu_cortex_m3/ti_lm3s6965")
        self.assertEqual(select_run({"testsuites":[qualified]}),qualified)
        for bad in (dict(suite,status="notrun"),dict(suite,platform="native_sim"),
                    dict(suite,testcases=[{"status":"failed"}]),dict(suite,testcases=[])):
            with self.assertRaises(ValueError):
                select_run({"testsuites":[bad]})
        with self.assertRaises(ValueError):
            select_run({"testsuites":[suite,suite]})

    def test_log_match_and_refusal(self):
        records={s:run(BINARY,s) for s in SCENARIOS}
        lines=["ZARC_FRAME "+s+" "+json.dumps(f)
               for s in SCENARIOS for f in records[s]["frames"]]
        raw="\n".join(lines+["ZARC_REPLAY_COMPLETE","PROJECT EXECUTION SUCCESSFUL"])
        self.assertEqual(set(compare_log(raw,records)),set(SCENARIOS))
        for bad in (raw.replace("PROJECT EXECUTION SUCCESSFUL",""),
                    raw.replace("ZARC_REPLAY_COMPLETE",""),"\n".join(lines[1:]+raw.splitlines()[-2:])):
            with self.assertRaises(ValueError):
                compare_log(bad,records)

if __name__=="__main__":
    unittest.main()
