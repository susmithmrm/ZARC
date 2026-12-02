# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from diagnostic_observation import EventPolicy,from_record
from reference_lab import run
BINARY=Path(sys.argv.pop(1))
def policy():
    return EventPolicy([{"id":"stale","fault_code":7,"diagnostic_code":"bench-stale","debounce":2,"aging":2,"max_occurrences":2,"max_age_ms":20}],
                       {"dependent":["stale"],"independent":[]})
class Fixture(unittest.TestCase):
    def test_actual_reference(self):
        for s,want in (("nominal","SIMULATED_AVAILABLE"),("stale","INHIBITED")):
            p=policy();r=from_record(run(BINARY,s),p,{"stale":True},{"stale":True})
            self.assertEqual(r["observation"]["function_availability"]["dependent"],want)
            self.assertEqual(p.snapshot(61)["function_availability"]["dependent"],"UNAVAILABLE")
    def test_storage_and_aging(self):
        p=policy()
        def step(i,f,enabled=True,storage=True,quality=1):
            p.observe({"logical_ms":i,"fault":f,"temperature_mc":25000,"quality":quality},{"stale":enabled},{"stale":storage})
            return p.snapshot(i)
        self.assertEqual(step(0,7)["events"]["stale"]["status"],"PENDING")
        r=step(1,7,storage=False)
        self.assertEqual(r["events"]["stale"]["occurrences"],0)
        self.assertEqual(r["function_availability"]["dependent"],"INHIBITED")
        self.assertEqual(step(2,7,enabled=False)["events"]["stale"]["last_measured_fault"],7)
        self.assertEqual(step(3,0)["events"]["stale"]["status"],"ACTIVE")
        self.assertEqual(step(4,0)["events"]["stale"]["status"],"INACTIVE")
        for i in (5,9,13):
            step(i,7);r=step(i+1,7);step(i+2,0);step(i+3,0)
        self.assertEqual(r["events"]["stale"]["occurrences"],2)
        self.assertEqual(r["events"]["stale"]["freeze_frame"]["fault"],7)
        self.assertEqual(step(17,7,quality=0)["function_availability"]["dependent"],"UNAVAILABLE")
        self.assertEqual(p.snapshot(17)["function_availability"]["independent"],"SIMULATED_AVAILABLE")
        with self.assertRaises(ValueError):step(16,0)
if __name__=="__main__":unittest.main()
