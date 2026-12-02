# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from incident_regression import reproduce,ALLOWED
from logical_coordinator import Coordinator
from reference_lab import run
BINARY=Path(sys.argv.pop(1))
class Fixture(unittest.TestCase):
    def test_incident(self):
        for s in ("nominal","invalid","stale","duplicate"):
            frames=run(BINARY,s)["frames"]
            data={"incident_id":"synthetic","private":"never export","observations":[dict(f,private="not approved") for f in frames]}
            report=reproduce(data,sorted(ALLOWED))
            self.assertEqual(report["scenario"],s)
            self.assertNotIn("private",str(report))
            self.assertEqual(reproduce(data,["now_ms"])["disposition"],"UNRESOLVED")
            for fields in (["now_ms", []], ["now_ms", "now_ms"], [True]):
                with self.assertRaises(ValueError):reproduce(data,fields)
            data["observations"][0]["now_ms"]="private text in numeric field"
            with self.assertRaises(ValueError):reproduce(data,["now_ms"])
    def test_clock(self):
        a="a"*32;b="b"*32;c=Coordinator(["ecu","sensor"],10,a)
        self.assertEqual(c.snapshot()["not_reported"],["ecu","sensor"])
        c.report("sensor",a,0,"READY");c.report("ecu",a,0,"UNAVAILABLE")
        self.assertEqual(c.snapshot()["unavailable"],["ecu"])
        self.assertEqual(c.snapshot()["not_reported"],[])
        with self.assertRaises(ValueError):c.advance()
        c.report("ecu",a,0,"READY");self.assertEqual(c.snapshot()["unavailable"],[])
        self.assertEqual(c.advance()["logical_ms"],10)
        self.assertEqual(c.snapshot()["not_reported"],["ecu","sensor"])
        with self.assertRaises(ValueError):c.report("ecu",a,0,"READY")
        c.reset(b);self.assertEqual(c.snapshot()["logical_ms"],0)
        with self.assertRaises(ValueError):c.reset(a)
        with self.assertRaises(ValueError):c.report("ecu",a,0,"READY")
if __name__=="__main__":unittest.main()
