# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Map the synthetic reference plant to a reviewed VSS catalog.

Explicit nearest-mm/s quantization; no real vehicle binding or authority.
"""
import argparse
from decimal import Decimal, ROUND_HALF_EVEN
import json
from pathlib import Path
from lab_recording import require
from reference_plant import run
from vss_mapping import BENCH, VERSION, forward, reverse, validate_catalog

def produce(raw, sha, steps=100, force_n=500.0):
    validate_catalog(raw,sha)
    plant=run(steps,force_n)
    samples=[]
    for frame in plant["frames"]:
        speed=Decimal(str(frame["speed_m_s"]))
        mm_s=int((speed*1000).to_integral_value(rounding=ROUND_HALF_EVEN))
        error=Decimal(mm_s)/1000-speed
        require(abs(error)<=Decimal("0.0005"),"speed quantization limit")
        sample={"id":BENCH,"unit":"mm/s","value":mm_s,"quality":"VALID",
                "logical_ms":frame["step"]*10,
                "authority":"synthetic-observation-only","schema_version":"1"}
        mapped=forward(sample,raw,sha)
        require(reverse(mapped,raw,sha)==sample,"round-trip mismatch")
        samples.append({"sample":mapped,"source_speed_m_s":str(speed),
                        "quantization_error_m_s":str(error)})
    return {"schema":1,"vss_release":VERSION,"catalog_sha256":sha,
            "model":"synthetic-analytic-model","parameters":plant["parameters"],
            "time_base":"logical-ms","quantization":"nearest mm/s; ties to even",
            "samples":samples,"qualification_asserted":False,
            "limitations":"Uncalibrated synthetic speed only; no physical sensor or vehicle binding."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("catalog",type=Path)
    p.add_argument("catalog_sha256")
    p.add_argument("--steps",type=int,default=100)
    p.add_argument("--force-n",type=float,default=500)
    args=p.parse_args()
    with args.catalog.open("rb") as f:raw=f.read(16*1024*1024+1)
    print(json.dumps(produce(raw,args.catalog_sha256,args.steps,args.force_n),
                     indent=2,allow_nan=False))
if __name__=="__main__":main()
