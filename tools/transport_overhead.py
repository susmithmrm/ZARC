# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Measure a fixed loopback replay and a separate in-process synthetic queue."""

import argparse
import json
from pathlib import Path
import socket
from threading import Thread
from time import monotonic, perf_counter_ns

from lab_recording import load, require
from recording_stream import MAX_STREAM_BYTES, RecordingReplay, canonical, make_server
from reference_lab import verify_oracle
from transport_provider import LocalTransport, Side, Status

REPEATS = 5
BYTE_LIMIT = MAX_STREAM_BYTES + 4096
FRAME_BYTES = 4096
SLOTS = 2


def loopback_get(port):
    """Count complete plaintext HTTP application bytes, not TCP/IP bytes."""
    request = (f"GET /events HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\n"
               "Connection: close\r\n\r\n").encode("ascii")
    deadline = monotonic() + 2.0
    data = bytearray()
    start = perf_counter_ns()
    with socket.create_connection(("127.0.0.1", port), timeout=0.5) as conn:
        conn.sendall(request)
        while True:
            left = deadline - monotonic()
            require(left > 0, "local observation deadline")
            conn.settimeout(left)
            piece = conn.recv(min(4096, BYTE_LIMIT + 1 - len(data)))
            if not piece:
                break
            data.extend(piece)
            require(len(data) <= BYTE_LIMIT, "local response limit")
    elapsed = perf_counter_ns() - start
    head, sep, body = bytes(data).partition(b"\r\n\r\n")
    lines = head.split(b"\r\n")
    require(bool(sep) and lines[0] == b"HTTP/1.0 200 OK", "unexpected replay HTTP response")
    headers = [line.partition(b":") for line in lines[1:]]
    sizes = [v.strip() for k, _, v in headers if k.lower() == b"content-length"]
    kinds = [v.strip() for k, _, v in headers if k.lower() == b"content-type"]
    require(sizes == [str(len(body)).encode("ascii")] and
            kinds == [b"text/event-stream; charset=utf-8"], "unexpected replay HTTP framing")
    return len(request), len(head) + len(sep), body, elapsed


def queue_sample(payload):
    queue = LocalTransport(FRAME_BYTES, SLOTS)
    session = queue.start()
    start = perf_counter_ns()
    offers = [queue.send(Side.A, session, payload).status for _ in range(SLOTS + 1)]
    reads = [queue.receive(Side.B, session) for _ in range(SLOTS)]
    elapsed = perf_counter_ns() - start
    require(offers == [Status.SENT] * SLOTS + [Status.FULL] and
            all(r.status == Status.RECEIVED and r.payload == payload for r in reads) and
            queue.receive(Side.B, session).status == Status.EMPTY, "queue accounting mismatch")
    return elapsed


def measure(record, offered_hz, app_budget_bytes_per_second):
    require(type(offered_hz) is int and 1 <= offered_hz <= 1000, "model offered rate")
    require(type(app_budget_bytes_per_second) is int and
            1 <= app_budget_bytes_per_second <= 10**9, "model byte budget")
    replay = RecordingReplay(record)
    verify_oracle(replay.record["frames"], replay.record["scenario"])
    frames = [canonical(frame) for frame in replay.record["frames"]]
    payload = max(frames, key=len)
    raw_bytes = sum(map(len, frames))
    encode_ns, exchange_ns, queue_ns = [], [], []
    expected = None
    with make_server(replay.record, port=0) as server:
        worker = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02})
        worker.start()
        try:
            for _ in range(REPEATS):
                start = perf_counter_ns()
                encoded = replay.stream()
                encode_ns.append(perf_counter_ns() - start)
                req, http, body, elapsed = loopback_get(server.server_port)
                exchange_ns.append(elapsed)
                require(body == encoded and len(body) >= raw_bytes, "replay payload mismatch")
                sizes = (req, http, len(body))
                require(expected is None or expected == sizes, "application byte counts changed")
                expected = sizes
                queue_ns.append(queue_sample(payload))
        finally:
            server.shutdown()
            worker.join(timeout=3)
            require(not worker.is_alive(), "local replay shutdown")
    request, headers, body = expected
    total = sum(expected)
    offered = total * offered_hz
    return {
        "schema": 1,
        "recording_sha256": replay.identity,
        "source_commit": replay.record["source_commit"],
        "binary_sha256": replay.record["binary_sha256"],
        "frame_count": len(frames),
        "bytes_per_exchange": {"request": request, "response_headers": headers,
                               "sse_body": body, "canonical_frame_payload": raw_bytes,
                               "sse_envelope": body - raw_bytes, "http_total": total},
        "local_processing_ns": {"standalone_sse_encode": encode_ns,
                                "loopback_connect_and_read": exchange_ns,
                                "in_process_queue_fill_refuse_drain": queue_ns},
        "queue_fixture": {"slots_per_direction": SLOTS, "frame_bytes_limit": FRAME_BYTES,
                          "queued_payload_extent_bytes": len(payload) * SLOTS,
                          "accepted": 2, "refused_full": 1, "delivered": 2},
        "model": {"exchanges_per_second": offered_hz, "app_budget_bytes_per_second": app_budget_bytes_per_second,
                  "offered_app_bytes_per_second": offered,
                  "app_budget_utilization_permille_ceiling":
                      (offered * 1000 + app_budget_bytes_per_second - 1) // app_budget_bytes_per_second},
        "limits": "loopback app bytes and local timing; budget modeled; no physical line or heap measurement",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", type=Path)
    parser.add_argument("--model-hz", type=int, required=True)
    parser.add_argument("--model-app-bytes-per-second", type=int, required=True)
    args = parser.parse_args()
    print(json.dumps(measure(load(args.recording), args.model_hz, args.model_app_bytes_per_second),
                     sort_keys=True))


if __name__ == "__main__":
    main()
