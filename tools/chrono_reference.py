# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Optional Project Chrono 9.0.0 mechanical cross-check, not a vehicle model."""
import argparse
import json
import math
from pathlib import Path
from lab_recording import require

def run(steps=100,dt=0.01):
    require(type(steps) is int and 1<=steps<=1000 and dt==0.01,"fixed reference scope")
    import pychrono as ch
    require(hasattr(ch,"CHRONO_VERSION") and str(ch.CHRONO_VERSION).startswith("9.0.0"),
            "requires Project Chrono 9.0.0 Python bindings")
    system=ch.ChSystemNSC()
    system.SetGravitationalAcceleration(ch.ChVector3d(0,0,0))
    body=ch.ChBody()
    body.SetMass(1000)
    body.SetPos(ch.ChVector3d(0,0,0))
    body.SetPosDt(ch.ChVector3d(2,0,0))
    system.Add(body)
    frames=[]
    for i in range(steps):
        system.DoStepDynamics(dt)
        t=(i+1)*dt
        p=body.GetPos().x
        v=body.GetPosDt().x
        require(math.isfinite(p) and math.isfinite(v) and abs(p-2*t)<=1e-6 and abs(v-2)<=1e-6,
                "Chrono inertial reference mismatch")
        frames.append({"time_s":t,"position_m":p,"speed_m_s":v})
    return {"provider":"Project Chrono","version":str(ch.CHRONO_VERSION),"frames":frames,
            "qualification_asserted":False,"limitations":"Free inertial rigid body, no tire, suspension, road or coupled plant."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    with a.output.open("x",encoding="utf-8") as f: json.dump(run(),f,allow_nan=False,indent=2)
if __name__=="__main__": main()
