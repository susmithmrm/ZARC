"""Proposed read-only projection of bench commands into one simulated VSS signal."""
# SPDX-License-Identifier: MIT
SIGNAL="Vehicle.Body.Lights.Beam.Low.IsOn"

def project(event):
    if event.get("role")!="body" or type(event.get("button")) is not bool:
        raise ValueError("only a body bench observation can be projected")
    return {"catalog":"COVESA VSS 5.0", "identifier":SIGNAL, "value":event["button"],
            "quality":"SIMULATED_COMMAND_PROJECTION", "environment":"SIL",
            "device_uptime_ms":event["device_uptime_ms"],"reverse_authority":False}
