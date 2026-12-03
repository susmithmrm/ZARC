# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Observe the fixed local codec across a Linux pseudoterminal, not a physical UART."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import pty
import select
import struct
import subprocess
from time import monotonic
import tty

GOLDEN = (
    (-40000, 1, bytes.fromhex("c063ffff01")),
    (20000, 0, bytes.fromhex("204e000000")),
    (125000, 1, bytes.fromhex("48e8010001")),
)


def read_exact(fd, length):
    data = bytearray()
    deadline = monotonic() + 2.0
    while len(data) < length:
        left = deadline - monotonic()
        if left <= 0 or not select.select([fd], [], [], left)[0]:
            raise TimeoutError("pseudoterminal reply deadline")
        chunk = os.read(fd, length - len(data))
        if not chunk:
            raise ValueError("short pseudoterminal reply")
        data.extend(chunk)
    return bytes(data)


def write_chunk(fd, chunk):
    if os.write(fd, chunk) != len(chunk):
        raise ValueError("short fixture write")


def exchange(binary, vectors):
    master, slave = pty.openpty()
    process = None
    try:
        # Keep the slave open so the parent can drain the final queued reply.
        tty.setraw(slave)
        process = subprocess.Popen([str(binary)], stdin=slave, stdout=slave, stderr=subprocess.PIPE)
        encoded = [struct.pack("<iB", temp, quality) for temp, quality, _ in vectors]
        expected = [frame for _, _, frame in vectors]
        if encoded != expected:
            raise ValueError("independent Python encoder disagrees with fixed bytes")
        transmit = b"".join(encoded)
        # One split inside the first record and one combined remaining write.
        # This controls sender writes, not kernel read or UART boundaries.
        write_chunk(master, transmit[:2])
        write_chunk(master, transmit[2:])
        received = read_exact(master, len(transmit))
        _, report = process.communicate(timeout=2)
        expected_report = "".join(f"{temp},{quality}\n" for temp, quality, _ in vectors).encode("ascii")
        decoded = list(struct.iter_unpack("<iB", received))
        if (process.returncode != 0 or report != expected_report or received != transmit or
                decoded != [(temp, quality) for temp, quality, _ in vectors]):
            raise ValueError("independent cross-process observation semantics differ")
        return {"vectors": [{"temperature_mc": temp, "quality": quality, "wire_hex": frame.hex()}
                            for temp, quality, frame in vectors],
                "write_sizes": [2, len(transmit) - 2], "reply_bytes": len(received)}
    finally:
        if process is not None and process.poll() is None:
            process.kill()
            process.communicate(timeout=2)
        os.close(slave)
        os.close(master)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture_binary", type=Path)
    args = parser.parse_args()
    binary = args.fixture_binary.resolve(strict=True)
    root = Path(__file__).resolve().parents[1]
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    if subprocess.check_output(["git", "status", "--porcelain", "--untracked-files=no"], cwd=root):
        raise ValueError("fixture requires clean tracked source")
    with binary.open("rb") as stream:
        before = hashlib.file_digest(stream, "sha256").hexdigest()
    sessions = [exchange(binary, GOLDEN), exchange(binary, GOLDEN[::-1])]
    with binary.open("rb") as stream:
        after = hashlib.file_digest(stream, "sha256").hexdigest()
    if before != after:
        raise ValueError("fixture binary changed")
    print(json.dumps({"schema": 1, "provider": "linux-raw-pseudoterminal",
                      "observation_profile": "zarc-fixed-temperature-v1",
                      "source_commit": revision, "binary_sha256": before,
                      "sessions": sessions, "physical_uart_verified": False,
                      "control_authority": False}, sort_keys=True))


if __name__ == "__main__":
    main()
