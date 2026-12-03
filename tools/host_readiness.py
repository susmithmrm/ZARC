# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Observe readiness of an exact local recording service without claiming physical readiness."""

import argparse
from hashlib import sha256
from http.client import HTTPConnection, HTTPException
import json
from pathlib import Path

from lab_recording import load, require
from recording_stream import MAX_STREAM_BYTES, RecordingReplay
from reference_lab import verify_oracle


class ReadinessObserver:
    def __init__(self, record):
        replay = RecordingReplay(record)
        verify_oracle(replay.record["frames"], replay.record["scenario"])
        self._expected_stream = sha256(replay.stream()).hexdigest()
        self._recording_identity = replay.identity

    def snapshot(self, port):
        require(type(port) is int and 1 <= port <= 65535, "invalid replay port")
        connection = HTTPConnection("127.0.0.1", port, timeout=0.25)
        state, reason = "UNAVAILABLE", "NO_RESPONSE"
        try:
            connection.request("GET", "/events", headers={"Connection": "close"})
            response = connection.getresponse()
            if response.status != 200 or response.headers.get_content_type() != "text/event-stream":
                reason = "NOT_ADMITTED_REPLAY"
            else:
                body = response.read(MAX_STREAM_BYTES + 1)
                if len(body) > MAX_STREAM_BYTES:
                    reason = "RESPONSE_LIMIT"
                elif sha256(body).hexdigest() != self._expected_stream:
                    reason = "RECORDING_MISMATCH"
                else:
                    state, reason = "READY", "EXACT_RECORDED_REPLAY"
        except (OSError, HTTPException):
            pass
        finally:
            connection.close()
        return {
            "schema": 1,
            "service": {
                "id": "recorded-thermal-observation",
                "state": state,
                "reason": reason,
                "recording_sha256": self._recording_identity if state == "READY" else None,
            },
            "physical": {"state": "UNAVAILABLE", "reason": "NO_PHYSICAL_SOURCE"},
            "capabilities": ["read-recording-service-status"],
            "control_authority": False,
            "current_measurement": False,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", type=Path)
    parser.add_argument("--port", type=int, required=True)
    args = parser.parse_args()
    print(json.dumps(ReadinessObserver(load(args.recording)).snapshot(args.port), sort_keys=True))


if __name__ == "__main__":
    main()
