# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Finite, read-only SSE replay of validated reference recordings.

This is recorded execution, not live controller telemetry or physical feedback.
"""
import argparse
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import re
from lab_recording import load, require, validate

MAX_STREAM_BYTES = 256 * 1024
CURSOR = re.compile(r"([0-9a-f]{64}):(0|[1-9][0-9]{0,2})")

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")

def event(kind, value, cursor=None):
    prefix = b"" if cursor is None else b"id: " + cursor.encode("ascii") + b"\n"
    return prefix + b"event: " + kind.encode("ascii") + b"\ndata: " + canonical(value) + b"\n\n"

class RecordingReplay:
    def __init__(self, record):
        validate(record)
        # Snapshot mutable caller input; each request observes one exact recording.
        raw = canonical(record)
        require(len(raw) <= 65536, "recording size")
        self.record = json.loads(raw)
        self.identity = hashlib.sha256(raw).hexdigest()

    def stream(self, last_event_id=None):
        record = self.record
        start = 0
        if last_event_id is not None:
            match = CURSOR.fullmatch(last_event_id)
            require(match is not None and match[1] == self.identity, "invalid replay cursor")
            previous = int(match[2])
            require(previous < len(record["frames"]), "invalid replay generation")
            start = previous + 1
        meta = {k: v for k, v in record.items() if k != "frames"}
        meta.update(recording_sha256=self.identity, mode="recorded-replay",
                    frame_count=len(record["frames"]), start_generation=start)
        events = [event("recording", meta)]
        for frame in record["frames"][start:]:
            cursor = self.identity + ":" + str(frame["generation"])
            events.append(event("frame", {"recording_sha256": self.identity, "frame": frame}, cursor))
        events.append(event("complete", {"recording_sha256": self.identity,
                                         "frame_count": len(record["frames"]),
                                         "live": False}))
        data = b"".join(events)
        require(len(data) <= MAX_STREAM_BYTES, "replay output limit")
        return data

class ReplayServer(HTTPServer):
    # Serial service and finite socket deadlines bound client resource use.
    def get_request(self):
        sock, addr = super().get_request()
        sock.settimeout(3)
        return sock, addr

def make_server(record, port=8765):
    require(type(port) is int and 0 <= port <= 65535, "invalid loopback port")
    replay = RecordingReplay(record)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            pass

        def response(self, status, body, content_type="text/plain; charset=utf-8"):
            self.close_connection = True
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Connection", "close")
            self.end_headers()
            if self.command != "HEAD":
                try:
                    self.wfile.write(body)
                except (BrokenPipeError, ConnectionResetError, TimeoutError):
                    pass

        def do_GET(self):
            host = "127.0.0.1:" + str(self.server.server_port)
            origins = self.headers.get_all("Origin", [])
            if (self.headers.get_all("Host", []) != [host] or
                    origins not in ([], ["http://" + host])):
                self.response(403, b"loopback origin required\n")
                return
            if (self.headers.get_all("Transfer-Encoding", []) or
                    self.headers.get_all("Content-Length", []) not in ([], ["0"])):
                self.response(400, b"request body not supported\n")
                return
            if self.path != "/events":
                self.response(404, b"unknown observation route\n")
                return
            cursors = self.headers.get_all("Last-Event-ID", [])
            if len(cursors) > 1:
                self.response(400, b"invalid replay cursor\n")
                return
            try:
                payload = replay.stream(cursors[0] if cursors else None)
            except ValueError:
                self.response(400, b"invalid replay cursor\n")
                return
            self.response(200, payload, "text/event-stream; charset=utf-8")

        def reject_method(self):
            self.response(405, b"read-only observation route\n")

        do_POST = do_PUT = do_PATCH = do_DELETE = do_OPTIONS = do_HEAD = reject_method

    return ReplayServer(("127.0.0.1", port), Handler)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", type=Path)
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    with make_server(load(args.recording), args.port) as server:
        print(f"Recorded replay: http://127.0.0.1:{server.server_port}/events", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass

if __name__ == "__main__":
    main()
