# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Predeclared scalar correlation guard-band; synthetic test data only until instrumented."""
from decimal import Decimal,InvalidOperation
from lab_recording import require
import re

def number(x):
    require(type(x) is str and re.fullmatch(r"-?(0|[1-9][0-9]{0,8})(\.[0-9]{1,6})?",x) is not None,"exact decimal")
    return Decimal(x)

def compare(plan,virtual,observed):
    require(type(plan) is dict and set(plan)=={"schema","condition_id","unit","tolerance","uncertainty","fixture_id","instrument_id","stimulus_id"} and type(plan["schema"]) is int and plan["schema"]==1,"plan schema")
    require(all(type(plan[k]) is str and 0<len(plan[k])<=128 for k in ("condition_id","unit","fixture_id","instrument_id","stimulus_id")),"declared identities")
    tol=number(plan["tolerance"]);u=number(plan["uncertainty"])
    require(tol>0 and 0<=u<=tol,"guard band")
    require(type(virtual) is list and type(observed) is list and 0<len(virtual)<=1000 and len(virtual)==len(observed),"sample inventory")
    rows=[];last=-1
    for v,o in zip(virtual,observed):
        for sample in (v,o):
            require(type(sample) is dict and set(sample)=={"logical_ms","value","stimulus_id","unit"} and
                    sample["stimulus_id"]==plan["stimulus_id"] and sample["unit"]==plan["unit"] and
                    type(sample["logical_ms"]) is int and 0<=sample["logical_ms"]<=86400000,"sample scope")
        require(v["logical_ms"]==o["logical_ms"] and v["logical_ms"]>last,"logical alignment")
        last=v["logical_ms"];delta=abs(number(v["value"])-number(o["value"]))
        status="WITHIN_GUARD_BAND" if delta+u<=tol else "OUTSIDE_TOLERANCE" if delta-u>tol else "INDETERMINATE"
        rows.append({"logical_ms":last,"absolute_error":str(delta),"status":status})
    return {"schema":1,"plan":plan,"rows":rows,"all_within":all(r["status"]=="WITHIN_GUARD_BAND" for r in rows),
            "qualification_asserted":False,"independent_review":"OPEN",
            "limits":"Caller-declared conditions and uncertainty; instrument calibration and physical origin not verified."}
