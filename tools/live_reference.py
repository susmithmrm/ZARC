# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Local read-only stream of actual running paced C reference output (POSIX)."""
import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import re
import selectors
import subprocess
import time
import uuid
from lab_recording import SCHEMA, PROVIDER, LIMITATIONS, SCENARIOS, digest, loads, require, validate, validate_frames
from reference_lab import ROOT, verify_oracle
from recording_stream import event

MAX_BYTES=16384
TWIN=ROOT/"lab/twin"
STATIC={"/":"index.html","/twin.js":"twin.js","/contracts.js":"contracts.js"}
MODULE=re.compile(r"/node_modules/three/(?:build/[A-Za-z0-9_.-]+\.js|(?:examples/jsm|src)/[A-Za-z0-9_/-]+\.js)")

def identity(binary,scenario):
    require(scenario in SCENARIOS,"scenario")
    revision=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    require(not subprocess.check_output(["git","status","--porcelain","--untracked-files=no"],cwd=ROOT,text=True).strip(),"tracked source modifications")
    return {"schema":SCHEMA,"provider":PROVIDER,"scenario":scenario,"binary_sha256":digest(binary),
            "source_commit":revision,"controller":"thermal-reference","clock":"logical-ms",
            "limitations":LIMITATIONS,"qualification_asserted":False}

def stream(binary,scenario):
    meta=identity(binary,scenario)
    epoch=uuid.uuid4().hex
    frames=[];pending=b"";size=0
    with subprocess.Popen([str(binary),scenario],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
                          stdin=subprocess.DEVNULL) as child:
        try:
            yield event("execution",{**meta,"execution_id":epoch,"mode":"live-synthetic-execution","frame_count":5})
            deadline=time.monotonic()+8
            with selectors.DefaultSelector() as selector:
                selector.register(child.stdout,selectors.EVENT_READ)
                while True:
                    remain=deadline-time.monotonic()
                    require(remain>0 and selector.select(remain),"producer timeout")
                    raw=os.read(child.stdout.fileno(),4096)
                    if not raw:break
                    size+=len(raw);require(size<=MAX_BYTES,"producer output limit")
                    pending+=raw
                    while b"\n" in pending:
                        line,pending=pending.split(b"\n",1)
                        require(len(frames)<5 and 0<len(line)<=1024,"producer frame count or size")
                        frames.append(loads(line.decode("utf-8")))
                        validate_frames(frames)
                        yield event("frame",{"execution_id":epoch,"frame":frames[-1]},epoch+":"+str(len(frames)-1))
            require(not pending and child.wait(timeout=max(.1,deadline-time.monotonic()))==0,"producer termination")
            require(digest(binary)==meta["binary_sha256"],"binary changed")
            validate({**meta,"frames":frames})
            verify_oracle(frames,scenario)
            yield event("complete",{"execution_id":epoch,"frame_count":len(frames),"oracle":"exact","live":False})
        finally:
            if child.poll() is None:child.kill()
            child.wait()

class LocalServer(HTTPServer):
    def get_request(self):
        sock,addr=super().get_request();sock.settimeout(3);return sock,addr

def make_server(binary,scenario="invalid",port=8766):
    binary=Path(binary).resolve()
    identity(binary,scenario)
    require(type(port) is int and 0<=port<=65535,"port")
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,fmt,*args):pass
        def headers_for(self,status,kind,length=None):
            self.close_connection=True
            self.send_response(status)
            self.send_header("Content-Type",kind)
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Cross-Origin-Resource-Policy","same-origin")
            self.send_header("Referrer-Policy","no-referrer")
            self.send_header("Connection","close")
            if length is not None:self.send_header("Content-Length",str(length))
            self.end_headers()
        def send_bytes(self,status,raw,kind="text/plain; charset=utf-8"):
            self.headers_for(status,kind,len(raw))
            try:self.wfile.write(raw)
            except (BrokenPipeError,ConnectionResetError,TimeoutError):pass
        def do_GET(self):
            host="127.0.0.1:"+str(self.server.server_port)
            if (self.headers.get_all("Host",[])!=[host] or
                self.headers.get_all("Origin",[]) not in ([],["http://"+host]) or
                self.headers.get("Sec-Fetch-Site") not in (None,"same-origin","none")):
                return self.send_bytes(403,b"local same-origin requests only")
            if self.headers.get_all("Transfer-Encoding",[]) or self.headers.get_all("Content-Length",[]) not in ([],["0"]):
                return self.send_bytes(400,b"body unsupported")
            if self.path=="/live-events":
                if self.headers.get("Last-Event-ID") is not None:
                    return self.send_bytes(400,b"live execution cannot resume")
                self.headers_for(200,"text/event-stream; charset=utf-8")
                generator=stream(binary,scenario)
                try:
                    for part in generator:self.wfile.write(part);self.wfile.flush()
                except (BrokenPipeError,ConnectionResetError,TimeoutError):pass
                except (ValueError,OSError,subprocess.SubprocessError):
                    try:self.wfile.write(event("execution-error",{"message":"producer or oracle failed"}))
                    except OSError:pass
                finally:generator.close()
                return
            name=STATIC.get(self.path)
            if name is None and MODULE.fullmatch(self.path):name=self.path[1:]
            if name is None:return self.send_bytes(404,b"unknown route")
            path=(TWIN/name).resolve()
            if not path.is_relative_to(TWIN.resolve()) or not path.is_file() or path.stat().st_size>8*1024*1024:
                return self.send_bytes(404,b"unknown asset")
            kind="text/html; charset=utf-8" if name.endswith(".html") else "text/javascript; charset=utf-8"
            self.send_bytes(200,path.read_bytes(),kind)
        def reject(self):self.send_bytes(405,b"read-only local reference")
        do_POST=do_PUT=do_PATCH=do_DELETE=do_OPTIONS=do_HEAD=reject
    return LocalServer(("127.0.0.1",port),Handler)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("binary",type=Path)
    p.add_argument("--scenario",choices=SCENARIOS,default="invalid")
    p.add_argument("--port",type=int,default=8766)
    a=p.parse_args()
    with make_server(a.binary,a.scenario,a.port) as server:
        print(f"Reference twin: http://127.0.0.1:{server.server_port}/",flush=True)
        try:server.serve_forever()
        except KeyboardInterrupt:pass
if __name__=="__main__":main()
