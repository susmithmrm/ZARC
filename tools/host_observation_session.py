# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Local read-only subprocess observation adapter, with no persisted validity."""
import json
import secrets
import sys
import time

from lab_recording import loads
from observation_link import Link

LIMIT = 1024


class HostSession:
    def __init__(self):
        self.epoch = secrets.token_hex(16)
        self.admitted = False
        self.link = Link(["temperature", "quality"], 60_000)

    def dispatch(self, request):
        if type(request) is not dict:
            raise ValueError("expected an object")
        op = request.get("op")
        ms = time.monotonic_ns() // 1_000_000
        if op == "hello" and set(request) == {"op"}:
            if not self.admitted:
                self.link.connect(self.epoch)
                self.admitted = True
            return {"status": "ADMITTED", "epoch": self.epoch}
        if op == "snapshot" and set(request) == {"op"}:
            return self.link.snapshot(ms)
        if op == "observe" and set(request) == {"op", "epoch", "sequence", "logical_ms", "values"}:
            status = self.link.receive(
                request["epoch"], request["sequence"], request["logical_ms"], ms, request["values"]
            )
            return {"status": status}
        raise ValueError("invalid operation fields")


def main():
    session = HostSession()
    while raw := sys.stdin.buffer.readline(LIMIT + 1):
        if len(raw) > LIMIT or not raw.endswith(b"\n"):
            print('{"status":"INVALID_FRAME"}', flush=True)
            return 2
        try:
            result = session.dispatch(loads(raw.decode("utf-8")))
        except (ValueError, RecursionError):
            result = {"status": "INVALID_REQUEST"}
        print(json.dumps(result, separators=(",", ":"), sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
