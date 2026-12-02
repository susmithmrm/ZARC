# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Optional, isolated FMI 2.0 Co-Simulation reference using FMPy 0.3.26.

Run only the independently provenance-reviewed upstream Reference-FMUs
Dahlquist artifact. The approved hash must come from outside this runner.
A hash is integrity, not a sandbox or approval.
"""
import argparse
from importlib.metadata import version
import json
import math
from pathlib import Path
import re
import zipfile
from lab_recording import require,digest

PROVIDER_VERSION="0.3.26"
REFERENCE_VERSION="0.0.39"
DT=0.1
STEPS=10
ANALYTIC_TOLERANCE=0.02
DISCRETE_TOLERANCE=1e-10

def compare(samples):
    require(len(samples)==STEPS+1,"unexpected output count")
    result=[]
    for i,(time,state) in enumerate(samples):
        t=float(time); x=float(state); expected=math.exp(-i*DT)
        require(math.isfinite(t) and math.isfinite(x) and abs(t-i*DT)<=1e-8,"communication grid")
        # The pinned upstream model declares FIXED_SOLVER_STEP=0.1 and forward Euler.
        discrete=(1-DT)**i
        require(abs(x-discrete)<=DISCRETE_TOLERANCE,"Dahlquist discrete mismatch at "+repr((t,x,discrete)))
        require(abs(x-expected)<=ANALYTIC_TOLERANCE,"Dahlquist analytic mismatch at "+repr((t,x,expected)))
        result.append({"time_s":t,"state":x,"analytic":expected,"error":x-expected,
                       "discrete_oracle":discrete,"discrete_error":x-discrete})
    return result

def review_archive(path,sha):
    path=Path(path)
    require(re.fullmatch(r"[a-f0-9]{64}",sha) is not None and
            0<path.stat().st_size<=64*1024*1024 and digest(path)==sha,"approved FMU identity")
    with zipfile.ZipFile(path) as archive:
        files=archive.infolist()
        require(0<len(files)<=4096 and sum(f.file_size for f in files)<=256*1024*1024,"FMU archive limits")
        names=set()
        for f in files:
            parts=f.filename.rstrip("/").split("/")
            require(f.filename not in names and not f.filename.startswith("/") and
                    "\\" not in f.filename and ":" not in f.filename and
                    all(p not in ("",".","..") for p in parts) and
                    ((f.external_attr>>16)&0o170000)!=0o120000,"unsupported FMU member")
            names.add(f.filename)
        require("modelDescription.xml" in names,"missing FMU model description")

def run(path,approved_sha):
    require(version("FMPy")==PROVIDER_VERSION,"requires pinned FMPy")
    review_archive(path,approved_sha)
    from fmpy import read_model_description,simulate_fmu
    md=read_model_description(str(path),validate=True)
    require(md.fmiVersion=="2.0" and md.coSimulation is not None and md.modelName=="Dahlquist",
            "expected FMI 2.0 Dahlquist co-simulation")
    variables={v.name:v for v in md.modelVariables}
    require("x" in variables and "k" in variables and variables["x"].type=="Real" and
            variables["k"].type=="Real","unexpected model variables")
    result=simulate_fmu(str(path),fmi_type="CoSimulation",start_time=0.0,stop_time=STEPS*DT,
                        step_size=DT,output_interval=DT,start_values={"x":1.0,"k":1.0},
                        output=["x"],validate=True,timeout=30)
    require(digest(path)==approved_sha,"FMU identity changed")
    frames=compare(list(zip(result["time"],result["x"])))
    return {"schema":1,"provider":"FMPy","provider_version":PROVIDER_VERSION,
            "reference_release":REFERENCE_VERSION,"fmi_version":"2.0","fmu_sha256":approved_sha,
            "communication_step_s":DT,"internal_fixed_solver_step_s":DT,
            "analytic_absolute_tolerance":ANALYTIC_TOLERANCE,"discrete_absolute_tolerance":DISCRETE_TOLERANCE,"frames":frames,
            "qualification_asserted":False,
            "limitations":"Scalar decay reference; no vehicle plant, coupled ECU or production FMU admission."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("fmu",type=Path)
    p.add_argument("approved_sha256")
    p.add_argument("output",type=Path)
    a=p.parse_args()
    require(not a.output.exists(),"new output required")
    result=run(a.fmu,a.approved_sha256)
    with a.output.open("x",encoding="utf-8") as f:json.dump(result,f,indent=2,allow_nan=False)
if __name__=="__main__":main()
