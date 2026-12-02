# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Analytic, synthetic coupled energy/thermal/mechanical reference, SI units.

No vehicle calibration, power electronics, tire/road, or physical control.
"""
import argparse
import json
import math
from lab_recording import require

DT=0.01
# Declared reference parameters; mechanical motion drives drag heat to thermal mass.
MASS=1000.0          # kg
C_TH=10000.0         # J/K
DRAG=100.0           # N s/m (linear damping)
H=20.0              # W/K
AMBIENT=293.15       # K
CAPACITY=1e6         # J
EFF=0.8
MAX_FORCE=1000.0    # N

def finite(x): return type(x) in (float,int) and math.isfinite(x)
def run(steps=1000,force_n=500.0,initial_speed=0.0,initial_temp=AMBIENT):
    require(type(steps) is int and 1<=steps<=10000,"step count")
    require(finite(force_n) and 0<=force_n<=MAX_FORCE,"force")
    require(finite(initial_speed) and 0<=initial_speed<=20,"speed")
    require(finite(initial_temp) and AMBIENT<=initial_temp<=350,"temperature")
    speed=float(initial_speed); temp=float(initial_temp); battery=CAPACITY; position=0.0
    external_heat=0.0
    initial_total=battery+0.5*MASS*speed**2+C_TH*(temp-AMBIENT)
    trace=[]
    for i in range(steps):
        # Exact solution of m dv/dt = F - b v for constant force over one step.
        equilibrium=force_n/DRAG
        delta=speed-equilibrium
        k=DRAG/MASS
        decay=math.exp(-k*DT)
        v_next=equilibrium+delta*decay
        dx=equilibrium*DT+delta*(-math.expm1(-k*DT))/k
        work=force_n*dx
        d_ke=0.5*MASS*(v_next*v_next-speed*speed)
        drag_heat=work-d_ke
        require(drag_heat>=-1e-8,"negative drag dissipation")
        used=work/EFF
        require(used<=battery,"synthetic energy store exhausted")
        battery-=used
        heat=drag_heat+used-work
        # Heat losses with an explicit bounded fixed step.
        loss=H*(temp-AMBIENT)*DT
        temp+=(heat-loss)/C_TH
        external_heat+=loss
        speed=v_next; position+=dx
        total=battery+0.5*MASS*speed**2+C_TH*(temp-AMBIENT)+external_heat
        residual=total-initial_total
        require(abs(residual)<=1e-6*initial_total and temp>=AMBIENT-1e-9 and battery>=0,
                "energy or state invariant")
        trace.append({"step":i+1,"time_s":(i+1)*DT,"position_m":position,"speed_m_s":speed,
                      "temperature_k":temp,"battery_j":battery,"ambient_heat_j":external_heat,
                      "energy_residual_j":residual})
    return {"schema":1,"provenance":"synthetic-analytic-model","dt_s":DT,"parameters":{
            "mass_kg":MASS,"heat_capacity_j_k":C_TH,"drag_n_s_m":DRAG,"heat_transfer_w_k":H,
            "ambient_k":AMBIENT,"battery_initial_j":CAPACITY,"efficiency":EFF,"force_n":force_n},
            "initial_speed_m_s":initial_speed,"initial_temp_k":initial_temp,"frames":trace,
            "qualification_asserted":False,"limitations":"Uncalibrated point mass, linear drag, lumped thermal mass and ideal energy store; no physical vehicle."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--steps",type=int,default=1000)
    p.add_argument("--force-n",type=float,default=500)
    args=p.parse_args()
    print(json.dumps(run(args.steps,args.force_n),allow_nan=False))
if __name__=="__main__": main()
