# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Actual Chrono mechanics and original C controller in a synthetic closed loop.

Trusted locally built fixed C bridge only. No physical actuator or actual vehicle.
"""
import argparse
import ctypes
import json
import math
from pathlib import Path
import subprocess
from lab_recording import digest,require
from reference_lab import ROOT
from chrono_coupled import provider
from reference_plant import run as analytic,DT,MASS,DRAG,EFF,CAPACITY,AMBIENT

STEPS=1000
THERMAL_CAPACITY=1000.0
PASSIVE_H=20.0
FAN_H=400.0
FAN_W=20.0
FORCE=500.0
INITIAL_TEMP=318.15

def controller(path):
    dll=ctypes.CDLL(str(Path(path).resolve()))
    dll.zarc_loop_reset.argtypes=[];dll.zarc_loop_reset.restype=ctypes.c_int
    dll.zarc_loop_step.argtypes=[ctypes.c_uint64,ctypes.c_int32,ctypes.c_uint32]
    dll.zarc_loop_step.restype=ctypes.c_uint32
    require(dll.zarc_loop_reset()==1,"controller reset")
    return dll

def run(binary,scenario):
    require(scenario in ("nominal","invalid"),"scenario")
    binary=Path(binary).resolve();before=digest(binary)
    revision=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    require(not subprocess.check_output(["git","status","--porcelain","--untracked-files=no"],cwd=ROOT,text=True).strip(),"tracked changes")
    c=controller(binary);ch,pid=provider()
    oracle=analytic(STEPS,FORCE,0.0)["frames"]
    system=ch.ChSystemNSC();system.SetGravitationalAcceleration(ch.ChVector3d(0,0,0))
    body=ch.ChBody();body.SetMass(MASS);body.SetPos(ch.ChVector3d(0,0,0));body.SetPosDt(ch.ChVector3d(0,0,0));system.Add(body)
    prior_x=prior_v=ambient_heat=external_heat=0.0
    temp=INITIAL_TEMP;battery=CAPACITY;initial=CAPACITY+THERMAL_CAPACITY*(temp-AMBIENT)
    frames=[];previous_demand=1000;expected_demand=1000;expected_fault=0;transitions=[]
    for i,ref in enumerate(oracle):
        sample=round((temp-273.15)*1000);quality=int(not(scenario=="invalid" and i==450))
        require(-40000<=sample<=125000,"temperature range")
        result=c.zarc_loop_step(i,sample,quality)
        demand=result&0xffff;fault=result>>16
        # Independently check the specified logical hysteresis and latched invalid quality.
        if not quality:expected_fault=3
        if expected_fault:expected_demand=1000
        elif sample>=40000:expected_demand=1000
        elif sample<=25000:expected_demand=0
        require((demand,fault)==(expected_demand,expected_fault),"controller semantic mismatch")
        if demand!=previous_demand:transitions.append({"generation":i,"demand_permille":demand})
        previous_demand=demand
        body.EmptyAccumulators()
        body.AccumulateForce(ch.ChVector3d(FORCE-DRAG*prior_v,0,0),body.GetPos(),False)
        system.DoStepDynamics(DT)
        v=float(body.GetPosDt().x);x=float(body.GetPos().x)
        require(math.isfinite(v) and math.isfinite(x) and v>=-1e-8 and x>=prior_x-1e-8,"mechanical bounds")
        require(abs(v-ref["speed_m_s"])<=0.01 and abs(x-ref["position_m"])<=0.1,"mechanical oracle")
        work=FORCE*(x-prior_x);dke=.5*MASS*(v*v-prior_v*prior_v)
        drag=work-dke;require(drag>=-0.1,"negative drag residual")
        traction=work/EFF;fan_draw=FAN_W*DT*demand/1000
        require(0<=traction+fan_draw<=battery,"energy store")
        battery-=traction+fan_draw
        heater=18000.0*DT if i>=500 else 0.0
        external_heat+=heater
        heat=max(0.0,drag)+traction-work+heater
        transfer=(PASSIVE_H+FAN_H*demand/1000)*(temp-AMBIENT)*DT
        temp+=(heat-transfer)/THERMAL_CAPACITY
        ambient_heat+=transfer+fan_draw
        residual=battery+.5*MASS*v*v+THERMAL_CAPACITY*(temp-AMBIENT)+ambient_heat-initial-external_heat
        require(abs(residual)<=10 and AMBIENT<=temp<=398.15,"energy and thermal bounds")
        frames.append({"generation":i,"logical_ms":i*10,"sample_temperature_mc":sample,"input_quality":quality,
                       "simulated_demand_permille":demand,"fault":fault,"plant_next_temperature_k":temp,
                       "speed_m_s":v,"position_m":x,"battery_j":battery,"ambient_heat_j":ambient_heat,
                       "external_heater_j":external_heat,"energy_residual_j":residual})
        prior_x=x;prior_v=v
    require(digest(binary)==before,"controller binary changed")
    require([t["demand_permille"] for t in transitions]==[0,1000],"closed-loop transition coverage")
    if scenario=="invalid":
        require(transitions[-1]["generation"]==450 and all(f["fault"]==3 for f in frames[450:]),"fault latching")
    else:
        require(transitions[-1]["generation"]>=500 and all(f["fault"]==0 for f in frames),"nominal transition")
    return {"schema":1,"scenario":scenario,"source_commit":revision,"controller_sha256":before,
            "mechanical_provider":pid,"step_s":DT,"thermal_parameters":{"heat_capacity_j_k":THERMAL_CAPACITY,
            "passive_w_k":PASSIVE_H,"fan_w_k":FAN_H,"fan_electrical_w":FAN_W,"heater_w_after_step_500":18000},
            "transitions":transitions,"frames":frames,"qualification_asserted":False,
            "limitations":"Synthetic uncalibrated point mass and lumped thermal state; heater is external synthetic energy. Demand affects only the model. FMI and SIL Kit are not part of this loop."}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("binary",type=Path)
    p.add_argument("scenario",choices=("nominal","invalid"));p.add_argument("output",type=Path)
    a=p.parse_args();require(not a.output.exists(),"new output required")
    result=run(a.binary,a.scenario)
    with a.output.open("x",encoding="utf-8") as f:json.dump(result,f,indent=2,allow_nan=False)
if __name__=="__main__":main()
