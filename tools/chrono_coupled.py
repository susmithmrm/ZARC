# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Execute the selected Chrono mechanical provider against the analytic plant.

The exact conda package identity is retained; no arbitrary model import.
"""
import argparse
import json
import math
from pathlib import Path
import sys
from lab_recording import require
from reference_plant import run as analytic, DT, MASS, DRAG, EFF, CAPACITY, C_TH, H, AMBIENT

def provider():
    metadata=Path(sys.prefix)/"conda-meta/pychrono-9.0.0-py310_4853.json"
    require(metadata.is_file(),"exact Project Chrono conda package metadata required")
    info=json.loads(metadata.read_text(encoding="utf-8"))
    require(info.get("name")=="pychrono" and info.get("version")=="9.0.0" and
            info.get("build")=="py310_4853" and info.get("subdir")=="linux-64",
            "Chrono package identity")
    url=info.get("url","")
    require(url.startswith("https://conda.anaconda.org/projectchrono/"),"Chrono package channel")
    import pychrono as ch
    return ch,{"name":info["name"],"version":info["version"],"build":info["build"],
               "url":url,"sha256":info.get("sha256"),"md5":info.get("md5")}

def run(steps=1000,force_n=500.0,initial_speed=0.0):
    expected=analytic(steps,force_n,initial_speed)
    ch,identity=provider()
    system=ch.ChSystemNSC()
    system.SetGravitationalAcceleration(ch.ChVector3d(0,0,0))
    body=ch.ChBody()
    body.SetMass(MASS)
    body.SetPos(ch.ChVector3d(0,0,0))
    body.SetPosDt(ch.ChVector3d(initial_speed,0,0))
    system.Add(body)
    prior_v=initial_speed; prior_x=0.0; battery=CAPACITY; temp=AMBIENT; ambient=0.0
    initial_energy=CAPACITY+.5*MASS*initial_speed**2
    frames=[]
    for oracle in expected["frames"]:
        body.EmptyAccumulators()
        # Explicit force coupling: drag is evaluated at the prior provider sample.
        body.AccumulateForce(ch.ChVector3d(force_n-DRAG*prior_v,0,0),body.GetPos(),False)
        system.DoStepDynamics(DT)
        v=float(body.GetPosDt().x);x=float(body.GetPos().x)
        require(math.isfinite(v) and math.isfinite(x) and v>=-1e-8 and x>=prior_x-1e-8,
                "invalid mechanical state")
        require(abs(v-oracle["speed_m_s"])<=0.01 and abs(x-oracle["position_m"])<=0.1,
                "mechanical trajectory tolerance")
        dx=x-prior_x;work=force_n*dx;delta_ke=.5*MASS*(v*v-prior_v*prior_v)
        drag_heat=work-delta_ke
        # The numerical integrator creates a discretization residual; retain it explicitly.
        if drag_heat<0:
            require(drag_heat>=-0.1,"unphysical negative drag heat")
        physical_heat=max(0.0,drag_heat)
        discretization=physical_heat-drag_heat
        draw=work/EFF
        require(0<=draw<=battery,"energy store range")
        battery-=draw
        loss=H*(temp-AMBIENT)*DT
        temp+=(physical_heat+draw-work-loss)/C_TH;ambient+=loss
        # Account for the numerical mechanical residual instead of hiding it in plant heat.
        total=battery+.5*MASS*v*v+C_TH*(temp-AMBIENT)+ambient
        numerical=total-initial_energy
        require(abs(numerical)<=10 and temp>=AMBIENT-1e-8,"coupled energy bound")
        frames.append({"time_s":oracle["time_s"],"position_m":x,"speed_m_s":v,
                       "battery_j":battery,"temperature_k":temp,"ambient_heat_j":ambient,
                       "energy_residual_j":numerical,"step_discretization_j":discretization,
                       "analytic_speed_m_s":oracle["speed_m_s"],"analytic_position_m":oracle["position_m"]})
        prior_v=v;prior_x=x
    return {"schema":1,"provider":"Project Chrono","provider_package":identity,"dt_s":DT,
            "force_n":force_n,"initial_speed_m_s":initial_speed,"frames":frames,
            "speed_tolerance_m_s":0.01,"position_tolerance_m":0.1,"energy_residual_limit_j":10,
            "qualification_asserted":False,
            "limitations":"Uncalibrated point mass with discrete force/drag feedback and lumped synthetic thermal and energy states. No road, tire, battery chemistry or physical correlation."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    p.add_argument("--steps",type=int,default=1000)
    p.add_argument("--force-n",type=float,default=500)
    p.add_argument("--initial-speed",type=float,default=0)
    a=p.parse_args()
    require(not a.output.exists(),"new output required")
    result=run(a.steps,a.force_n,a.initial_speed)
    with a.output.open("x",encoding="utf-8") as f:json.dump(result,f,indent=2,allow_nan=False)
if __name__=="__main__":main()
