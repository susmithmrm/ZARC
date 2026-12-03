# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Handoff one immutable historical observation to an independent local C process."""

import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from lab_recording import load
from reference_lab import verify_oracle

SEALS = fcntl.F_SEAL_GROW | fcntl.F_SEAL_SHRINK | fcntl.F_SEAL_WRITE | fcntl.F_SEAL_SEAL


def handoff(binary, row, epoch, expected_epoch, *, seal=True):
    # Descriptor inheritance is limited to this new anonymous fixture buffer.
    flags = os.MFD_CLOEXEC | os.MFD_ALLOW_SEALING
    fd = os.memfd_create("zarc-observation-fixture", flags=flags)
    peer = None
    try:
        payload = struct.pack("<QiB", epoch, row["temperature_mc"], row["input_quality"])
        if os.write(fd, payload) != len(payload):
            raise ValueError("short fixture write")
        if seal:
            fcntl.fcntl(fd, fcntl.F_ADD_SEALS, SEALS)
        peer = subprocess.Popen([str(binary), str(fd), str(expected_epoch)], pass_fds=(fd,),
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    finally:
        os.close(fd)
    # The consumer only starts mapping after the producer relinquishes the fd.
    try:
        out, err = peer.communicate(input=b"R", timeout=3)
    except subprocess.TimeoutExpired:
        peer.kill()
        peer.communicate(timeout=3)
        raise
    if err:
        raise ValueError("unexpected fixture diagnostics")
    return peer.returncode, out


def verify(binary, recording):
    verify_oracle(recording["frames"], recording["scenario"])
    checks = []
    for generation, epoch in ((2, 1), (3, 2)):
        row = recording["frames"][generation]
        expected = f'{epoch},{row["temperature_mc"]},{row["input_quality"]}\n'.encode("ascii")
        if handoff(binary, row, epoch, epoch) != (0, expected):
            raise ValueError("sealed observation handoff mismatch")
        checks.append({"generation": generation, "epoch": epoch, "bytes": struct.calcsize("<QiB"),
                       "quality": row["input_quality"]})
    row = recording["frames"][2]
    if handoff(binary, row, 1, 2) != (6, b""):
        raise ValueError("previous epoch admitted")
    if handoff(binary, row, 1, 1, seal=False) != (3, b""):
        raise ValueError("unsealed buffer admitted")
    return checks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture_binary", type=Path)
    parser.add_argument("recording", type=Path)
    args = parser.parse_args()
    binary = args.fixture_binary.resolve(strict=True)
    recording = load(args.recording)
    checks = verify(binary, recording)
    with binary.open("rb") as stream:
        peer_hash = hashlib.file_digest(stream, "sha256").hexdigest()
    print(json.dumps({"schema": 1, "provider": "linux-sealed-anonymous-buffer",
                      "source_commit": recording["source_commit"],
                      "recording_binary_sha256": recording["binary_sha256"],
                      "peer_binary_sha256": peer_hash, "handoffs": checks,
                      "checked": ["immutable exact length", "producer relinquished descriptor",
                                  "fresh peer per handoff", "previous epoch refused", "unsealed refused"],
                      "control_authority": False}, sort_keys=True))


if __name__ == "__main__":
    main()
