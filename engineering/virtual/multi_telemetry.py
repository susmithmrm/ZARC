"""Read-only, bounded four-ECU capture stream and laboratory visualization."""
# SPDX-License-Identifier: MIT
from __future__ import annotations
import argparse
import json
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from .provider import ROLES, VARIANTS, MAX_CAPTURE, parse_event, parse_capture, read_capture

def stream(capture: Path, variant: str, live: bool, idle_timeout=45):
    if variant not in VARIANTS: raise ValueError("unknown scenario variant")
    if capture.is_symlink(): raise ValueError("invalid capture directory")
    handles={}; sequence=dict.fromkeys(ROLES,0); ticks=dict.fromkeys(ROLES,-1)
    ready=set(); done=set(); rejected=False
    deadline=time.monotonic()+idle_timeout
    try:
        while len(done)<len(ROLES):
            progress=False
            for role in ROLES:
                if role in done: continue
                path=capture/f"{role}.uart"
                if role not in handles:
                    if not path.exists(): continue
                    if path.is_symlink() or not path.is_file(): raise ValueError("invalid UART file")
                    handles[role]=path.open("rb")
                h=handles[role];pos=h.tell();raw=h.readline(4097)
                if len(raw)>4096: raise ValueError("oversized UART line")
                if not raw.endswith(b"\n"):
                    h.seek(pos);continue
                if h.tell()>MAX_CAPTURE: raise ValueError("capture limit exceeded")
                progress=True
                line=raw.decode("utf-8").strip()
                if not line.startswith("ZARC-VEH "): continue
                lifecycle=None;data=None
                if line==f"ZARC-VEH READY {role}" and role not in ready and sequence[role]==0:
                    ready.add(role);lifecycle="READY"
                elif line=="ZARC-VEH REJECT gateway malformed" and role=="gateway" and role in ready and not rejected and sequence[role]==0:
                    rejected=True;lifecycle="REJECTED_MALFORMED_FIXTURE"
                elif line==f"ZARC-VEH DONE {role}" and role in ready and sequence[role]==3:
                    done.add(role);lifecycle="DONE"
                else:
                    e=parse_event(line,role)
                    if role not in ready or e["sequence"]!=sequence[role] or e["device_uptime_ms"]<=ticks[role]:
                        raise ValueError("native event ordering mismatch")
                    expected_button=(sequence[role]==1)
                    expected_duty=VARIANTS[variant] if role=="body" and expected_button else 0
                    if e["button"]!=expected_button or e["duty"]!=expected_duty:
                        raise ValueError("native logical observation mismatch")
                    if role=="gateway" and not rejected: raise ValueError("missing rejection marker")
                    sequence[role]+=1;ticks[role]=e["device_uptime_ms"];data=e
                yield {"schema":"zarc.multi-ecu-observation/1","role":role,
                       "lifecycle":lifecycle,"observation":data,"variant":variant,
                       "environment":"SIL","quality":"UNVERIFIED_OBSERVATION",
                       "mode":"LIVE_CAPTURE" if live else "RECORDED_REPLAY",
                       "clock_domain":f"{role}.device-uptime",
                       "host_observed_utc":datetime.now(timezone.utc).isoformat(),
                       "acceptance":"NOT RUN","reverse_authority":False}
            if progress: deadline=time.monotonic()+idle_timeout
            elif not live or time.monotonic()>=deadline: raise ValueError("capture incomplete or idle")
            else: time.sleep(.025)
        # Re-evaluate the exact complete raw files; trailing invalid markers fail.
        for role in ROLES:
            parse_capture(read_capture(capture/f"{role}.uart"),role,variant)
    finally:
        for h in handles.values(): h.close()

PAGE="""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ZARC multi-ECU laboratory</title><style>
:root{color-scheme:dark}body{margin:0;background:#101926;color:#e3eef8;font:15px system-ui}
main{max-width:1100px;margin:auto;padding:24px}header{border-bottom:1px solid #405065;padding-bottom:15px}
h1{font-size:clamp(23px,3vw,34px);margin:0}p{line-height:1.55}.meta{color:#aac2dd}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px}
.node{background:#1b2c40;border:1px solid #405870;padding:14px;border-radius:12px;min-height:130px}
.node strong{display:block;font-size:17px}.node output{display:block;white-space:pre-wrap;overflow-wrap:anywhere;font:13px monospace;margin-top:12px}
.bus{border-top:3px solid #52bdc2;text-align:center;padding:8px;color:#90dee4;margin:16px 0}
.scene{height:310px;display:grid;place-items:center;perspective:700px}
.car{width:205px;height:300px;position:relative;transform:rotateX(58deg) rotateZ(-27deg);transform-style:preserve-3d;background:#394f69;border:5px solid #6b819d;border-radius:52px 52px 36px 36px;box-shadow:0 12px 0 #233247}
.roof{position:absolute;inset:82px 36px;background:#102840;border-radius:22px;transform:translateZ(38px)}
.wheel{position:absolute;width:37px;height:60px;background:#090e18;border-radius:8px}
.w1{left:-20px;top:48px}.w2{right:-20px;top:48px}.w3{left:-20px;bottom:48px}.w4{right:-20px;bottom:48px}
.lamp{position:absolute;top:8px;width:62px;height:22px;border-radius:9px;background:#283c37}
.l1{left:10px}.l2{right:10px}.on{background:#a2ffb5;box-shadow:0 0 25px #55f798}
#bar{height:12px;background:#365069;border-radius:6px;overflow:hidden}#fill{height:100%;width:0;background:#76d6c6}
</style><main><header><h1>ZARC multi-ECU engineering bench</h1>
<p class="meta">Native SIL observations · independent device clock domains · acceptance NOT RUN · no command authority</p>
<p id="status">Connecting to local capture…</p></header>
<p>Illustrative vehicle visualization of the body's <strong>commanded</strong> lamp and PWM state, not measured physical vehicle state.</p>
<div class="scene"><div class="car"><div class="roof"></div><div class="wheel w1"></div><div class="wheel w2"></div><div class="wheel w3"></div><div class="wheel w4"></div><div class="lamp l1"></div><div class="lamp l2"></div></div></div>
<p id="command">No observed body command</p><div id="bar"><div id="fill"></div></div>
<div class="bus">Isolated native CAN FD fixture · host display order is not synchronized device time</div>
<div class="grid">
<div class="node"><strong>Sensor ECU</strong><output id="sensor">Unavailable</output></div>
<div class="node"><strong>Gateway ECU</strong><output id="gateway">Unavailable</output></div>
<div class="node"><strong>Body ECU</strong><output id="body">Unavailable</output></div>
<div class="node"><strong>Observer ECU</strong><output id="observer">Unavailable</output></div>
</div></main><script>
const nodes=new Map(),roles=['sensor','gateway','body','observer'];
const status=document.getElementById('status'),source=new EventSource('/events');
function render(role,d){
  const n=nodes.get(role)||{lifecycle:'UNAVAILABLE'};
  if(d.lifecycle)n.lifecycle=d.lifecycle;
  if(d.observation)n.observation=d.observation;
  nodes.set(role,n);
  const e=n.observation;
  document.getElementById(role).textContent=n.lifecycle+(e?'\nsequence '+e.sequence+'\nlocal uptime '+e.device_uptime_ms+' ms\nbutton '+e.button+'\nPWM command '+e.duty+'%':'')+'\n'+d.quality;
  if(role==='body'&&e){
    document.querySelectorAll('.lamp').forEach(l=>l.classList.toggle('on',e.button));
    document.getElementById('fill').style.width=e.duty+'%';
    document.getElementById('command').textContent='Body commanded lamp '+(e.button?'on':'off')+' | PWM '+e.duty+'%';
  }
}
function finish(message){
 source.close();status.textContent=message;
 document.querySelectorAll('.lamp').forEach(l=>l.classList.remove('on'));
 document.getElementById('fill').style.width='0%';
 document.getElementById('command').textContent='Last recorded values are historical; live state unavailable';
}
source.onmessage=event=>{const d=JSON.parse(event.data);if(roles.includes(d.role)){status.textContent=d.mode+' | '+d.variant+' | '+d.quality;render(d.role,d);}};
source.addEventListener('done',()=>finish('Capture complete; displayed records are historical'));
source.addEventListener('invalid',()=>finish('Invalid or incomplete capture; no live claim'));
source.onerror=()=>finish('Disconnected; values are stale');
</script></html>"""

def handler(capture,variant,live):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path=="/":
                self.send_response(200);self.send_header("Content-Type","text/html; charset=utf-8")
                self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff")
                self.send_header("Content-Security-Policy","default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'")
                self.end_headers();self.wfile.write(PAGE.encode())
            elif self.path=="/events":
                self.send_response(200);self.send_header("Content-Type","text/event-stream")
                self.send_header("Cache-Control","no-store");self.end_headers()
                try:
                    for row in stream(capture,variant,live):
                        self.wfile.write(("data: "+json.dumps(row,separators=(",",":"))+"\n\n").encode())
                        self.wfile.flush()
                    self.wfile.write(b"event: done\ndata: {}\n\n")
                except (ValueError,OSError):
                    try:self.wfile.write(b"event: invalid\ndata: {}\n\n")
                    except OSError:pass
            else:self.send_error(404)
    return Handler

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("capture",type=Path)
    p.add_argument("variant",choices=VARIANTS);p.add_argument("--live",action="store_true")
    p.add_argument("--port",type=int,default=8767);a=p.parse_args()
    with HTTPServer(("127.0.0.1",a.port),handler(a.capture,a.variant,a.live)) as server:server.serve_forever()
if __name__=="__main__":main()
