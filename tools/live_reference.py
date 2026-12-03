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
from urllib.parse import urlsplit, unquote
from lab_recording import SCHEMA, PROVIDER, LIMITATIONS, NATIVE_PROVIDER, NATIVE_LIMITATIONS, SCENARIOS, digest, loads, require, validate, validate_frames
from native_replay import parse_output
from reference_lab import ROOT, verify_oracle
from recording_stream import event

MAX_BYTES=16384
TWIN=ROOT/"lab/twin"
STATIC={"/":"index.html","/twin.js":"twin.js","/contracts.js":"contracts.js"}
MODULE=re.compile(r"/node_modules/three/(?:build/[A-Za-z0-9_.-]+\.js|(?:examples/jsm|src)/[A-Za-z0-9_/-]+\.js)")

def identity(binary,scenario,native=None):
    require(scenario in SCENARIOS,"scenario")
    revision=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    require(not subprocess.check_output(["git","status","--porcelain","--untracked-files=no"],cwd=ROOT,text=True).strip(),"tracked source modifications")
    meta={"schema":SCHEMA,"provider":PROVIDER,"scenario":scenario,"binary_sha256":digest(binary),
            "source_commit":revision,"controller":"thermal-reference","clock":"logical-ms",
            "limitations":LIMITATIONS,"qualification_asserted":False}
    if native is not None:
        commit,manifest=native
        require(re.fullmatch(r"[a-f0-9]{40}",commit) is not None,"Zephyr commit")
        meta.update(schema=2,provider=NATIVE_PROVIDER,limitations=NATIVE_LIMITATIONS,
                    provider_details={"zephyr_commit":commit,"manifest_sha256":digest(manifest),"board":"native_sim/native/64"})
    return meta

def stream(binary,scenario,native=None):
    meta=identity(binary,scenario,native)
    epoch=uuid.uuid4().hex
    frames=[];pending=b"";size=0;native_lines=[]
    command=[str(binary)] if native is not None else [str(binary),scenario]
    limit=65536 if native is not None else MAX_BYTES
    with subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
                          stdin=subprocess.DEVNULL) as child:
        try:
            yield event("execution",{**meta,"execution_id":epoch,"mode":"live-synthetic-execution","frame_count":5})
            deadline=time.monotonic()+(30 if native is not None else 8)
            with selectors.DefaultSelector() as selector:
                selector.register(child.stdout,selectors.EVENT_READ)
                while True:
                    remain=deadline-time.monotonic()
                    require(remain>0 and selector.select(remain),"producer timeout")
                    raw=os.read(child.stdout.fileno(),4096)
                    if not raw:break
                    size+=len(raw);require(size<=limit,"producer output limit")
                    pending+=raw
                    while b"\n" in pending:
                        line,pending=pending.split(b"\n",1)
                        text=line.rstrip(b"\r").decode("utf-8")
                        if native is not None:
                            native_lines.append(text)
                            prefix="ZARC_FRAME "+scenario+" "
                            if not text.startswith(prefix):continue
                            text=text[len(prefix):]
                        require(len(frames)<5 and 0<len(text)<=1024,"producer frame count or size")
                        frames.append(loads(text))
                        validate_frames(frames)
                        yield event("frame",{"execution_id":epoch,"frame":frames[-1]},epoch+":"+str(len(frames)-1))
            require(not pending and child.wait(timeout=max(.1,deadline-time.monotonic()))==0,"producer termination")
            require(digest(binary)==meta["binary_sha256"],"binary changed")
            if native is not None:
                require(digest(native[1])==meta["provider_details"]["manifest_sha256"],"native manifest changed")
                require(parse_output("\n".join(native_lines))[scenario]==frames,"native run mismatch")
            validate({**meta,"frames":frames})
            verify_oracle(frames,scenario)
            yield event("complete",{"execution_id":epoch,"frame_count":len(frames),"oracle":"exact","live":False})
        finally:
            if child.poll() is None:child.kill()
            child.wait()

class LocalServer(HTTPServer):
    def get_request(self):
        sock,addr=super().get_request();sock.settimeout(3);return sock,addr

def make_server(binary,scenario="invalid",port=8766,native=None,portal=None):
    binary=Path(binary).resolve()
    meta=identity(binary,scenario,native)
    if portal is not None:
        portal=Path(portal).resolve()
        require(portal.is_dir() and (portal/'index.html').is_file(), 'built portal directory required')
        manifest=loads((portal/'evidence-manifest.json').read_text(encoding='utf-8'))
        require(manifest.get('source_commit')==meta['source_commit'] and manifest.get('qualification_asserted') is False, 'portal revision mismatch')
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
                generator=stream(binary,scenario,native)
                try:
                    for part in generator:self.wfile.write(part);self.wfile.flush()
                except (BrokenPipeError,ConnectionResetError,TimeoutError):pass
                except (ValueError,OSError,subprocess.SubprocessError):
                    try:self.wfile.write(event("execution-error",{"message":"producer or oracle failed"}))
                    except OSError:pass
                finally:generator.close()
                return
            # Only the explicitly selected built portal is served, under a fixed local prefix.
            if portal is not None and self.path.startswith("/portal/"):
                try:
                    path=unquote(urlsplit(self.path).path)[len("/portal/"):]
                    if not path or path.endswith("/"):path+="index.html"
                    if not re.fullmatch(r"[A-Za-z0-9_./-]{1,400}",path) or ".." in path.split("/"):
                        return self.send_bytes(404,b"unknown portal asset")
                    target=(portal/path).resolve()
                    kinds={".html":"text/html; charset=utf-8",".css":"text/css; charset=utf-8",
                           ".js":"text/javascript; charset=utf-8",".json":"application/json",
                           ".wasm":"application/wasm",".svg":"image/svg+xml",".png":"image/png",
                           ".jpg":"image/jpeg",".jpeg":"image/jpeg",".webp":"image/webp"}
                    kind=kinds.get(target.suffix.lower())
                    if target.name=="LICENSE":kind="text/plain; charset=utf-8"
                    if (not kind or not target.is_relative_to(portal) or not target.is_file()
                            or target.stat().st_size>8*1024*1024):
                        return self.send_bytes(404,b"unknown portal asset")
                    return self.send_bytes(200,target.read_bytes(),kind)
                except (OSError,ValueError):
                    return self.send_bytes(404,b"unknown portal asset")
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
    p.add_argument("--native",nargs=2,metavar=("ZEPHYR_COMMIT","FROZEN_MANIFEST"))
    p.add_argument("--portal-dir",type=Path,help="serve matching built portal under /portal/ on loopback only")
    a=p.parse_args()
    native=None if a.native is None else (a.native[0],Path(a.native[1]).resolve())
    with make_server(a.binary,a.scenario,a.port,native,a.portal_dir) as server:
        print(f"Reference twin: http://127.0.0.1:{server.server_port}/",flush=True)
        try:server.serve_forever()
        except KeyboardInterrupt:pass
if __name__=="__main__":main()
