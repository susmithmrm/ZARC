# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from service_lifecycle import Lifecycle
def desc(name,deps):
    return {"id":name,"version":"1.0.0","dependencies":deps,"mandatory":True,"memory_bytes":10,"access":"OBSERVATION_ONLY","deadline_ms":10}
class Fixture(unittest.TestCase):
    def make(self):return Lifecycle([desc("sensor",[]),desc("observer",["sensor"])],"epoch-a",20)
    def ready(self):
        s=self.make();s.startup(True,True,0);s.initialization("epoch-a","sensor","OK",10)
        s.initialization("epoch-a","observer","OK",20);return s
    def test_dependency_and_timeout(self):
        for config,hw in ((False,True),(True,False)):
            s=self.make();s.startup(config,hw,0);self.assertEqual(s.state,"UNAVAILABLE")
        s=self.make();s.startup(True,True,0);s.initialization("epoch-a","sensor","OK",1)
        s.initialization("epoch-a","observer","PENDING",9);s.tick(12)
        self.assertEqual(s.snapshot()["released"],["sensor"]);self.assertEqual(s.state,"UNAVAILABLE")
        s=self.make();s.startup(True,True,0)
        with self.assertRaises(ValueError):s.initialization("epoch-a","observer","OK",0)
        self.assertEqual(s.observation("epoch-a","sensor")["status"],"UNAVAILABLE")
    def test_lifecycle(self):
        s=self.ready();self.assertEqual(s.state,"READY");s.quiesce(21)
        self.assertEqual(s.observation("epoch-a","observer")["status"],"UNAVAILABLE")
        s.suspend(22);s.resume(True,True,23);self.assertEqual(s.state,"READY")
        s.quiesce(24);s.suspend(25);s.resume(False,True,26)
        self.assertEqual(s.snapshot()["released"],["observer","sensor"])
        s.stop(27);s.startup(True,True,28);self.assertEqual(s.state,"STARTING")
        s.reset("epoch-b","DECLARED_RESET",True,29)
        self.assertEqual(s.snapshot()["retained_state"],"NOT_REUSED")
        self.assertTrue(s.snapshot()["retained_declared_valid"])
        s.startup(True,True,30)
        with self.assertRaises(ValueError):s.initialization("epoch-a","sensor","OK",30)
        with self.assertRaises(ValueError):s.reset("epoch-a","UNKNOWN",False,31)
    def test_catalog(self):
        items=[desc("a",[])];s=Lifecycle(items,"epoch-a",20)
        items[0]["deadline_ms"]=100
        s.startup(True,True,0);s.tick(11)
        self.assertEqual(s.state,"UNAVAILABLE")
        for items in ([desc("a",["b"])],[desc("a",["b"]),desc("b",["a"])]):
            with self.assertRaises(ValueError):Lifecycle(items,"epoch-a",20)
        with self.assertRaises(ValueError):Lifecycle([desc("a",[])],"epoch-a",9)
if __name__=="__main__":unittest.main()
