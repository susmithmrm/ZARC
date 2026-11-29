import subprocess
import sys
import time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"host"))
from zarc_host.lab_backend import LabBackend
from process_readiness import start_controller
controller=start_controller([sys.argv[1],"301"])
backend=None
try:
    backend=LabBackend(controller.port)
    snapshot=backend.subscribe(1)
    if snapshot["status"]!="COMPLETED" or snapshot["value"]!=1:raise AssertionError(snapshot)
    if backend.capabilities!={1:True}:raise AssertionError(backend.capabilities)
    unavailable=backend.snapshot(99)
    if unavailable["status"]!="UNAVAILABLE":raise AssertionError(unavailable)
    epoch=dict(boot=backend.boot,session=backend.session)
    accepted=backend.request(1,2,1000)
    if accepted["status"]!="ACCEPTED":raise AssertionError(accepted)
    initial_status=backend.request_status(accepted["request_id"],**epoch)
    if initial_status["status"]!="ACCEPTED":raise AssertionError(initial_status)
    until=time.monotonic()+3
    cursor=snapshot["sequence"]
    while True:
        event=backend.event(cursor,**epoch)
        if event["status"]=="COMPLETED":
            if event["sequence"]!=cursor+1 or event["quality"]!=1:
                raise AssertionError(event)
            cursor=event["sequence"]
            if event["value"]==2:break
            if event["value"]!=1 or time.monotonic()>=until:
                raise AssertionError(event)
            continue
        if event["status"]!="BUSY" or time.monotonic()>=until:
            raise AssertionError(event)
        time.sleep(.02)
    completed=backend.request_status(accepted["request_id"],**epoch)
    if completed["status"]!="COMPLETED":raise AssertionError(completed)
    unknown=backend.event(event["sequence"]+1000000,**epoch)
    if unknown["status"]!="UNKNOWN_OUTCOME":raise AssertionError(unknown)
    backend.invalidate()
    unknown=backend.event(cursor,**epoch)
    if unknown["status"]!="UNKNOWN_OUTCOME" or backend.capabilities!={}:
        raise AssertionError(unknown)
    fresh=backend.subscribe(1)
    if fresh["status"]!="COMPLETED" or fresh["value"]!=2:raise AssertionError(fresh)
    if not backend.session>epoch["session"] or backend.boot!=epoch["boot"]:
        raise AssertionError((backend.boot,backend.session,epoch))
    if backend.capabilities!={1:True}:raise AssertionError(backend.capabilities)
    unknown=backend.request_status(accepted["request_id"],**epoch)
    if unknown["status"]!="UNKNOWN_OUTCOME":raise AssertionError(unknown)
finally:
    if backend is not None:backend.invalidate()
    controller.close()
