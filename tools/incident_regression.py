# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Purpose-limited synthetic incident to fixed regression mapping."""
from lab_recording import require,validate_frames,SCENARIOS
from reference_lab import verify_oracle
import re
ALLOWED={"generation","now_ms","sequence","measured_ms","temperature_mc","input_quality","simulated_demand_permille","fault"}

def reproduce(incident,approved_fields):
    require(type(incident) is dict and type(incident.get("incident_id")) is str and
            re.fullmatch(r"[a-zA-Z0-9_-]{1,64}",incident["incident_id"]) is not None,"incident identity")
    require(type(approved_fields) is list and len(approved_fields)<=len(ALLOWED)
            and all(type(k) is str and k in ALLOWED for k in approved_fields)
            and len(set(approved_fields))==len(approved_fields),"approved field set")
    require(type(incident.get("observations")) is list and len(incident["observations"])<=120,"observation inventory")
    selected=[]
    for row in incident["observations"]:
        require(type(row) is dict,"observation")
        # Only bounded integer observations may leave this synthetic fixture.
        allowed={}
        for k in approved_fields:
            if k not in row:continue
            v=row[k]
            require(type(v) is int and -2**31<=v<=2**64-1,"invalid approved observation value")
            allowed[k]=v
        selected.append(allowed)
    missing=sorted(ALLOWED-set(approved_fields)|{k for k in approved_fields if any(k not in r for r in selected)})
    matches=[]
    if not missing and selected:
        try:
            validate_frames(selected)
            for s in SCENARIOS:
                try:verify_oracle(selected,s);matches.append(s)
                except ValueError:pass
        except ValueError:pass
    disposition="MATCHED_FIXED_REGRESSION" if len(matches)==1 else "UNRESOLVED"
    return {"schema":1,"incident_id":incident["incident_id"],"purpose":"synthetic-regression",
            "approved_fields":sorted(approved_fields),"observations":selected,"missing_fields":missing,
            "scenario":matches[0] if len(matches)==1 else None,"disposition":disposition,
            "scenario_version":"thermal-fixed-v1","qualification_asserted":False,
            "limits":"Only approved fields copied; no incident identity authentication or actual field evidence."}
