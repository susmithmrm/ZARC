"""Actual COVESA local routing, generated gRPC, broker and controller.
No Ethernet wire conformance, remote client authentication or SD multicast claim.
"""
import hashlib
import os
from pathlib import Path
import ssl
import subprocess
import sys
import tempfile
import time

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"host"))
from zarc_host.broker import Gateway
from zarc_host.lab_backend import LabBackend
from zarc_host.security import Policy,Principal
from zarc_host.grpc_service import start
from process_readiness import cleanup_process, start_controller

def run(*args):
    subprocess.run(["openssl",*map(str,args)],check=True,timeout=20,
                   stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)

with tempfile.TemporaryDirectory() as directory:
    p=Path(directory);ca=p/"ca.pem";ca_key=p/"ca.key"
    run("req","-x509","-newkey","rsa:2048","-nodes","-keyout",ca_key,
        "-out",ca,"-subj","/CN=ZARC SOMEIP fixture CA","-days","1",
        "-addext","basicConstraints=critical,CA:TRUE",
        "-addext","keyUsage=critical,keyCertSign,cRLSign")
    def issue(name,server=False):
        cert,key,csr,ext=(p/(name+s) for s in (".pem",".key",".csr",".ext"))
        ext.write_text("basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\n"+
            ("extendedKeyUsage=serverAuth\nsubjectAltName=IP:127.0.0.1\n" if server else "extendedKeyUsage=clientAuth\n"))
        run("req","-new","-newkey","rsa:2048","-nodes","-keyout",key,"-out",csr,"-subj","/CN="+name)
        run("x509","-req","-in",csr,"-CA",ca,"-CAkey",ca_key,"-CAcreateserial","-out",cert,"-days","1","-extfile",ext)
        return cert,key
    cert,key=issue("localhost",True);client_cert,client_key=issue("someip-readonly")
    digest=hashlib.sha256(ssl.PEM_cert_to_DER_cert(client_cert.read_text())).hexdigest()
    policy=Policy({digest:Principal("someip-fixture",frozenset({1}),frozenset(),8)})
    controller=start_controller([sys.argv[1],"501"])
    backend=server=provider=peer=None
    env={**os.environ,"VSOMEIP_CONFIGURATION":str(ROOT/"host/someip/local-fixture.json")}
    try:
        backend=LabBackend(controller.port)
        server,port=start(Gateway(policy,backend),certificate=cert.read_bytes(),
                          key=key.read_bytes(),trust_roots=ca.read_bytes())
        with (p/"provider.log").open("w+") as log:
            provider=subprocess.Popen([sys.argv[2],f"127.0.0.1:{port}",str(ca),str(client_cert),str(client_key)],
                                      env=env,stdout=log,stderr=log)
            try:
                # The provider has no standalone readiness pipe. The peer's
                # successful availability -> snapshot -> health exchange is
                # the readiness proof; liveness alone is never sufficient.
                peer=subprocess.Popen([sys.argv[3]],env=env,stdout=subprocess.PIPE,
                                      stderr=subprocess.PIPE,text=True)
                try:
                    deadline=time.monotonic()+18
                    while peer.poll() is None:
                        if provider.poll() is not None:
                            raise RuntimeError(f"SOME/IP provider exited with status {provider.returncode}")
                        remaining=deadline-time.monotonic()
                        if remaining<=0:
                            raise TimeoutError("SOME/IP peer readiness deadline exceeded")
                        time.sleep(min(.05,remaining))
                    stdout,stderr=peer.communicate(timeout=1)
                    print(stdout,stderr)
                    if peer.returncode!=0:raise AssertionError((peer.returncode,stdout,stderr))
                    if provider.poll() is not None:
                        raise AssertionError("SOME/IP provider exited after handshake")
                except BaseException:
                    log.flush();log.seek(0);print(log.read())
                    raise
                finally:
                    if peer.poll() is None:cleanup_process(peer,timeout=2)
                    try:peer.communicate(timeout=1)
                    finally:
                        for stream in (peer.stdout,peer.stderr):stream.close()
                    peer=None
            finally:
                if provider.poll() is None:cleanup_process(provider,timeout=5)
                provider=None
    finally:
        if provider is not None:cleanup_process(provider,timeout=5)
        if server is not None:server.stop(0).wait(5)
        if backend is not None:backend.invalidate()
        controller.close()
