"""Independent generated gRPC client, authenticated host and desktop controller."""
import hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import socket
import ssl
import subprocess
import sys
import tempfile
import time

import grpc
import zarc_service_pb2 as pb
import zarc_service_pb2_grpc as rpc

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"host"))
from zarc_host.broker import Gateway
from zarc_host.security import Policy,Principal
from zarc_host.lab_backend import LabBackend
from zarc_host.grpc_service import Service, start
from process_readiness import start_controller

openssl=shutil.which("openssl")
if not openssl:raise RuntimeError("OpenSSL fixture dependency required")
def run(*args):
    subprocess.run([openssl,*map(str,args)],check=True,timeout=20,
                   stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)

def start_auth_probe(gateway, certificate, key, trust_roots):
    """Let TLS complete without a certificate so Service can return UNAUTHENTICATED.

    The production endpoint above still requires mTLS. This auxiliary loopback
    probe avoids misclassifying a TLS-handshake UNAVAILABLE as an auth result.
    """
    credentials=grpc.ssl_server_credentials(((key,certificate),),
                                            root_certificates=trust_roots,
                                            require_client_auth=False)
    server=grpc.server(ThreadPoolExecutor(max_workers=1),maximum_concurrent_rpcs=1)
    rpc.add_IndicatorServiceServicer_to_server(Service(gateway),server)
    port=server.add_secure_port("127.0.0.1:0",credentials)
    if not port:raise OSError("auth probe bind failed")
    server.start()
    return server,port

with tempfile.TemporaryDirectory() as directory:
    p=Path(directory);ca=p/"ca.pem";ca_key=p/"ca.key"
    run("req","-x509","-newkey","rsa:2048","-nodes","-keyout",ca_key,
        "-out",ca,"-subj","/CN=ZARC test CA","-days","1",
        "-addext","basicConstraints=critical,CA:TRUE",
        "-addext","keyUsage=critical,keyCertSign,cRLSign")
    def issue(name,server=False):
        cert,key,csr,ext=(p/(name+s) for s in (".pem",".key",".csr",".ext"))
        ext.write_text("basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\n"+
            ("extendedKeyUsage=serverAuth\nsubjectAltName=IP:127.0.0.1\n" if server else "extendedKeyUsage=clientAuth\n"))
        run("req","-new","-newkey","rsa:2048","-nodes","-keyout",key,"-out",csr,"-subj","/CN="+name)
        run("x509","-req","-in",csr,"-CA",ca,"-CAkey",ca_key,"-CAcreateserial","-out",cert,"-days","1","-extfile",ext)
        return cert,key
    def digest(cert):
        return hashlib.sha256(ssl.PEM_cert_to_DER_cert(cert.read_text())).hexdigest()
    server_cert,server_key=issue("localhost",True)
    reader_cert,reader_key=issue("observer")
    writer_cert,writer_key=issue("operator")
    unknown_cert,unknown_key=issue("unknown")
    policy=Policy({digest(reader_cert):Principal("reader",frozenset({1}),frozenset(),50),
                   digest(writer_cert):Principal("writer",frozenset({1}),frozenset({1}),50,update_read=True)})
    controller=start_controller([sys.argv[1],"401"])
    backend=server=probe=None;channels=[]
    try:
        backend=LabBackend(controller.port)
        gateway=Gateway(policy,backend)
        server,port=start(gateway,certificate=server_cert.read_bytes(),
                          key=server_key.read_bytes(),trust_roots=ca.read_bytes())
        def stub(cert=None,key=None,endpoint=None):
            credentials=grpc.ssl_channel_credentials(root_certificates=ca.read_bytes(),
                         private_key=key.read_bytes() if key else None,certificate_chain=cert.read_bytes() if cert else None)
            channel=grpc.secure_channel(f"127.0.0.1:{endpoint or port}",credentials)
            channels.append(channel)
            return rpc.IndicatorServiceStub(channel)
        reader=stub(reader_cert,reader_key);writer=stub(writer_cert,writer_key)
        snapshot=pb.SnapshotRequest(capability=1)
        intent=pb.Intent(capability=1,desired=pb.INDICATOR_ON,validity_ms=1000)
        first=reader.GetSnapshot(snapshot,timeout=5)
        if not first.HasField("status") or first.status!=pb.COMPLETED or first.value!=pb.INDICATOR_OFF:
            raise AssertionError(first)
        denied=reader.GetUpdateStatus(pb.UpdateStatusQuery(),timeout=5)
        if denied.status!=pb.DENIED:raise AssertionError(denied)
        unavailable=writer.GetUpdateStatus(pb.UpdateStatusQuery(),timeout=5)
        if unavailable.status!=pb.UNAVAILABLE:raise AssertionError(unavailable)
        healthy=reader.GetHealth(snapshot,timeout=5)
        if (not healthy.HasField("status") or healthy.status!=pb.COMPLETED or
                not healthy.ready or healthy.failures):
            raise AssertionError(healthy)
        if healthy.boot!=first.boot or healthy.source_sequence<=0:raise AssertionError(healthy)
        denied=reader.GetHealth(pb.SnapshotRequest(capability=2),timeout=5)
        if denied.status!=pb.DENIED:raise AssertionError(denied)
        denied=reader.RequestState(intent,timeout=5)
        if denied.status!=pb.DENIED:raise AssertionError(denied)
        accepted=writer.RequestState(intent,timeout=5)
        if (not accepted.HasField("status") or accepted.status!=pb.ACCEPTED or
                not accepted.request_id):
            raise AssertionError(accepted)
        if accepted.boot!=first.boot or not accepted.session:raise AssertionError(accepted)
        query=pb.RequestStatusQuery(capability=1,request_id=accepted.request_id,
                                    boot=accepted.boot,session=accepted.session)
        denied=reader.GetRequestStatus(query,timeout=3)
        if denied.status!=pb.DENIED:raise AssertionError(denied)
        pending=writer.GetRequestStatus(query,timeout=3)
        if pending.status not in (pb.ACCEPTED,pb.COMPLETED):raise AssertionError(pending)
        end=time.monotonic()+3
        while True:
            observed=reader.GetSnapshot(snapshot,timeout=3)
            if observed.value==pb.INDICATOR_ON:
                if observed.quality!=pb.QUALITY_VALID:raise AssertionError(observed)
                break
            if time.monotonic()>=end:raise AssertionError(observed)
            time.sleep(.05)
        completed=writer.GetRequestStatus(query,timeout=3)
        if completed.status!=pb.COMPLETED:raise AssertionError(completed)
        query.session+=1
        unknown=writer.GetRequestStatus(query,timeout=3)
        if unknown.status!=pb.UNKNOWN_OUTCOME:raise AssertionError(unknown)
        unauthorized=stub(unknown_cert,unknown_key)
        try:
            unauthorized.GetSnapshot(snapshot,timeout=3)
            raise AssertionError("unknown certificate accepted")
        except grpc.RpcError as e:
            if e.code()!=grpc.StatusCode.PERMISSION_DENIED:
                raise AssertionError((e.code(),grpc.StatusCode.PERMISSION_DENIED))
        authorized=reader.GetSnapshot(snapshot,timeout=3)
        if authorized.status!=pb.COMPLETED or authorized.value!=pb.INDICATOR_ON:
            raise AssertionError(authorized)

        # The mTLS endpoint rejects an absent certificate during TLS, before
        # gRPC can produce an authentication status. Prove that transport
        # rejection directly rather than treating UNAVAILABLE as auth evidence.
        no_certificate=ssl.create_default_context(ssl.Purpose.SERVER_AUTH,cafile=ca)
        no_certificate.minimum_version=ssl.TLSVersion.TLSv1_3
        try:
            with socket.create_connection(("127.0.0.1",port),timeout=3) as raw:
                with no_certificate.wrap_socket(raw,server_hostname="127.0.0.1") as tls:
                    if tls.recv(1):
                        raise AssertionError("mTLS endpoint accepted a missing certificate")
        except (ssl.SSLError,ConnectionResetError):
            pass
        authorized=reader.GetSnapshot(snapshot,timeout=3)
        if authorized.status!=pb.COMPLETED:raise AssertionError(authorized)

        # Exercise the service's missing-certificate auth status on an
        # auxiliary TLS endpoint where the handshake is allowed to complete.
        probe,probe_port=start_auth_probe(gateway,server_cert.read_bytes(),
                                          server_key.read_bytes(),ca.read_bytes())
        missing=stub(endpoint=probe_port)
        try:
            missing.GetSnapshot(snapshot,timeout=3)
            raise AssertionError("missing certificate accepted")
        except grpc.RpcError as e:
            if e.code()!=grpc.StatusCode.UNAUTHENTICATED:
                raise AssertionError((e.code(),grpc.StatusCode.UNAUTHENTICATED))
        authorized=reader.GetSnapshot(snapshot,timeout=3)
        if authorized.status!=pb.COMPLETED or authorized.value!=pb.INDICATOR_ON:
            raise AssertionError(authorized)
        print("Generated gRPC service, certificate scope and independent feedback passed")
    finally:
        for channel in channels:channel.close()
        if probe is not None:probe.stop(0).wait(5)
        if server is not None:server.stop(0).wait(5)
        if backend is not None:backend.invalidate()
        controller.close()
