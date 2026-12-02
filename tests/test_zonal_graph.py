# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import copy
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from zonal_graph import resolve,render
from scoped_evidence import sha,canonical
def fixture(distributed):
    node=lambda id:{"id":id,"board":"synthetic","resources":["io"],"power_domains":["pwr"]}
    native={"schema":1,"source_commit":"a"*40,"source_sha256":"b"*64,"nodes":[node("front"),node("rear")] if distributed else [{"id":"front","board":"synthetic","resources":["io","io2"],"power_domains":["pwr"]}]}
    port=lambda direction:{"id":"temperature","direction":direction,"contract":"temperature","version":"1.0.0","required":direction=="INPUT"}
    c=lambda id,node,io,direction:{"id":id,"version":"1.0.0","node":node,"owns":[io],"power_domain":"pwr","ports":[port(direction)]}
    a={"schema":1,"id":"zonal" if distributed else "standalone","native_sha256":sha(canonical(native)),
       "components":[c("sensor","front","io","OUTPUT"),c("observer","rear" if distributed else "front","io" if distributed else "io2","INPUT")],
       "routes":[{"source":["sensor","temperature"],"sink":["observer","temperature"],"transport":"OBSERVATION_LINK" if distributed else "LOCAL"}],
       "wake_dependencies":[{"domain":["rear","pwr"],"requires":["front","pwr"]}] if distributed else []}
    return native,a
class Graph(unittest.TestCase):
    def test_graph(self):
        for distributed in (False,True):
            n,a=fixture(distributed);g=resolve(n,a)
            self.assertEqual(len(g["resource_owners"]),2)
            self.assertEqual(g,resolve(n,a))
            self.assertIn("sensor.temperature -> observer.temperature",render(g))
            self.assertIn("front/io: sensor",render(g))
            self.assertIn("temperature@1.0.0",render(g))
            self.assertEqual(g["routes"][0]["contract"],{"id":"temperature","version":"1.0.0"})
            self.assertFalse(g["qualification_asserted"])
            for edit in ("routes","duplicate","power","version"):
                bad=copy.deepcopy(a)
                if edit=="routes":bad["routes"]=[]
                elif edit=="duplicate":bad["components"][1]["node"]="front";bad["components"][1]["owns"]=["io"]
                elif edit=="power":bad["components"][0]["power_domain"]="missing"
                else:bad["components"][0]["ports"][0]["version"]="2.0.0"
                with self.assertRaises(ValueError):resolve(n,bad)
        n,a=fixture(True);a["wake_dependencies"].append({"domain":["front","pwr"],"requires":["rear","pwr"]})
        with self.assertRaises(ValueError):resolve(n,a)
if __name__=="__main__":unittest.main()
