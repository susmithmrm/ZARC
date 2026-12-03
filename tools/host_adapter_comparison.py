# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Exercise one actual C artifact through direct and loopback live adapters."""
import argparse
import http.client
import json
import platform
from pathlib import Path
import re
import subprocess
from threading import Thread

from lab_recording import SCENARIOS, digest, loads, require
from live_reference import make_server
from reference_lab import ROOT, verify_oracle

MAX_STREAM = 32768
EXECUTION_ID = re.compile(r"[0-9a-f]{32}")


def write(path, data):
    path.write_text(json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def direct(binary, scenario, output):
    command = [str(binary), scenario]
    result = subprocess.run(command, capture_output=True, timeout=8, check=False)
    (output / "direct-stdout.ndjson").write_bytes(result.stdout)
    (output / "direct-stderr.txt").write_bytes(result.stderr)
    write(output / "direct-command.json", {"argv": command, "returncode": result.returncode})
    require(result.returncode == 0 and not result.stderr and 0 < len(result.stdout) <= 16384,
            "direct process failed or exceeded its bounded frame stream")
    frames = [loads(line) for line in result.stdout.decode("utf-8").splitlines()]
    verify_oracle(frames, scenario)
    return frames


def parse_sse(raw, scenario, revision, binary_hash):
    require(0 < len(raw) <= MAX_STREAM and raw.endswith(b"\n\n"), "invalid or partial SSE stream")
    records = []
    for block in raw.decode("ascii").split("\n\n")[:-1]:
        fields = {}
        for line in block.split("\n"):
            key, value = line.split(": ", 1)
            require(key in ("id", "event", "data") and key not in fields, "invalid SSE envelope")
            fields[key] = value
        require({"event", "data"} <= fields.keys(), "missing SSE event data")
        records.append((fields["event"], fields.get("id"), loads(fields["data"])))
    require([kind for kind, _, _ in records] == ["execution", *["frame"] * 5, "complete"],
            "unexpected live execution ordering")
    _, cursor, start = records[0]
    execution = start.get("execution_id")
    require(cursor is None and type(execution) is str and EXECUTION_ID.fullmatch(execution)
            and start.get("scenario") == scenario and start.get("source_commit") == revision
            and start.get("binary_sha256") == binary_hash and start.get("frame_count") == 5
            and start.get("mode") == "live-synthetic-execution"
            and start.get("qualification_asserted") is False, "live execution identity mismatch")
    frames = []
    for i, (_, cursor, event) in enumerate(records[1:-1]):
        require(cursor == f"{execution}:{i}" and event.get("execution_id") == execution,
                "live frame cursor or execution mismatch")
        frames.append(event["frame"])
    _, cursor, complete = records[-1]
    require(cursor is None and complete == {"execution_id": execution, "frame_count": 5,
                                             "oracle": "exact", "live": False},
            "live execution did not complete successfully")
    verify_oracle(frames, scenario)
    return frames, execution


def request(port, method):
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=9)
    try:
        connection.request(method, "/live-events")
        result = connection.getresponse()
        return result.status, result.getheader("Content-Type"), result.read(MAX_STREAM + 1)
    finally:
        connection.close()


def live(binary, scenario, revision, binary_hash, output):
    with make_server(binary, scenario, port=0) as server:
        require(server.server_address[0] == "127.0.0.1", "expected loopback-only host adapter")
        runner = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02})
        runner.start()
        try:
            status, kind, body = request(server.server_port, "GET")
            refused, _, rejected_body = request(server.server_port, "POST")
        finally:
            server.shutdown()
            runner.join(timeout=3)
    (output / "live-stdout.sse").write_bytes(body)
    (output / "live-post-response.txt").write_bytes(rejected_body)
    write(output / "live-adapter.json", {"scope": "loopback-only", "route": "/live-events",
                                        "get": status, "content_type": kind, "post": refused})
    require(status == 200 and kind == "text/event-stream; charset=utf-8", "incorrect live read response")
    require(refused == 405, "expected read-only observation boundary")
    return parse_sse(body, scenario, revision, binary_hash)


def compare(binary, output):
    binary, output = binary.resolve(), output.resolve()
    require(binary.is_file() and not output.exists(), "trusted local executable and new output directory required")
    git = lambda *args: subprocess.check_output(["git", "-C", str(ROOT), *args], text=True, timeout=15).strip()
    require(not git("status", "--porcelain", "--untracked-files=no"), "tracked checkout is not clean")
    revision = git("rev-parse", "HEAD")
    binary_hash = digest(binary)
    output.mkdir()
    observations = []
    seen = set()
    for scenario in SCENARIOS:
        scoped = output / scenario
        scoped.mkdir()
        a = direct(binary, scenario, scoped)
        require(digest(binary) == binary_hash, "direct invocation changed the artifact")
        b, execution = live(binary, scenario, revision, binary_hash, scoped)
        require(digest(binary) == binary_hash and a == b and execution not in seen,
                "adapter frame, artifact or execution identity discrepancy")
        seen.add(execution)
        write(scoped / "matched-frames.json", a)
        observations.append({"scenario": scenario, "frames": len(a), "live_execution_id": execution})
    summary = {"schema": 1, "source_commit": revision, "artifact_sha256": binary_hash,
               "adapters": ["direct-process-ndjson", "loopback-live-sse"],
               "scenarios": observations, "semantic_match": "EXACT_LOGICAL_FRAMES",
               "verified_live_methods": {"GET": 200, "POST": 405}, "authority": "OBSERVATION_ONLY",
               "host_scope": "same Linux operating system and controller executable",
               "host_platform": platform.platform(), "python": platform.python_version(),
               "distinct_os_configurations": "OPEN", "production_admission": "OPEN",
               "qualification_asserted": False, "physical_execution": "NOT RUN"}
    write(output / "comparison.json", summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = compare(args.binary, args.output)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
