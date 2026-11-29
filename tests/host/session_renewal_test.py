"""Exercise real loopback retention saturation and explicit retirement."""
import subprocess
import sys
import time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"host"))
from zarc_host.lab_backend import LabBackend
from process_readiness import start_controller
controller=start_controller([sys.argv[1],"601"])
backend=None
try:
    backend=LabBackend(controller.port)
    initial=backend.snapshot(1)
    if initial["status"]!="COMPLETED":raise AssertionError(initial)
    epoch=dict(boot=backend.boot,session=backend.session)
    first=None
    for i in range(16):
        accepted=backend.request(1,2 if i%2==0 else 1,1000)
        if accepted["status"]!="ACCEPTED":raise AssertionError(accepted)
        if first is None:first=accepted
        if i==0:
            renewal=backend.renew_session()
            if renewal["status"]!="BUSY" or backend.session!=epoch["session"]:
                raise AssertionError(renewal)
        deadline=time.monotonic()+2
        while True:
            status=backend.request_status(accepted["request_id"],**epoch)["status"]
            if status=="COMPLETED":break
            if time.monotonic()>=deadline:
                raise AssertionError(f"request {accepted['request_id']} remained {status}")
            time.sleep(.02)
    busy=backend.request(1,2,1000)
    if busy["status"]!="BUSY":raise AssertionError(busy)
    retained=backend.request_status(first["request_id"],**epoch)
    if retained["status"]!="COMPLETED":raise AssertionError(retained)
    renewed=backend.renew_session()
    if renewed["status"]!="COMPLETED" or renewed["session"]!=epoch["session"]+1:
        raise AssertionError(renewed)
    unknown=backend.request_status(first["request_id"],**epoch)
    if unknown["status"]!="UNKNOWN_OUTCOME":raise AssertionError(unknown)
    fresh=backend.subscribe(1)
    if fresh["status"]!="COMPLETED":raise AssertionError(fresh)
    admitted=backend.request(1,2,1000)
    if admitted["status"]!="ACCEPTED":raise AssertionError(admitted)
finally:
    if backend is not None:backend.invalidate()
    controller.close()
