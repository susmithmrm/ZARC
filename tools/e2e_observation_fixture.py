# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Observe checksum and normal counter wrap on fixed local synthetic records."""

import argparse
from binascii import crc_hqx
from importlib.metadata import version
import json
from pathlib import Path
import struct

from e2e.p05 import e2e_p05_check, e2e_p05_protect

from lab_recording import load, require
from reference_lab import verify_oracle

PROVIDER_VERSION = "1.0.0"
FIXTURE_DATA_ID = 0x37B1
STARTING_COUNTER = 254


def check_recording(record):
    require(version("autosar-e2e") == PROVIDER_VERSION, "fixture provider version")
    verify_oracle(record["frames"], record["scenario"])
    observed = []
    sender_counter = STARTING_COUNTER
    require(crc_hqx(b"123456789", 0xFFFF) == 0x29B1, "independent CRC reference")
    for generation, frame in enumerate(record["frames"]):
        raw_observation = struct.pack("<iB", frame["temperature_mc"], frame["input_quality"])
        packet = bytearray(b"\x00\x00" + bytes([sender_counter]) + raw_observation)
        e2e_p05_protect(packet, FIXTURE_DATA_ID, increment_counter=True)
        require(len(packet) == 8 and packet[3:] == raw_observation, "fixture payload changed")
        counter = packet[2]
        require(counter == ((STARTING_COUNTER + generation + 1) & 0xFF), "normal counter progression")
        require(e2e_p05_check(packet, FIXTURE_DATA_ID), "provider checksum validation")
        independent_crc = crc_hqx(packet[2:] + FIXTURE_DATA_ID.to_bytes(2, "little"), 0xFFFF)
        require(int.from_bytes(packet[:2], "little") == independent_crc, "independent checksum disagreement")
        observed.append({"generation": generation, "counter": counter,
                         "fixture_quality": frame["input_quality"], "crc": independent_crc,
                         "payload_preserved": True})
        sender_counter = counter
    return {"schema": 1, "fixture": "historical-temperature-p05-offset-zero",
            "source_commit": record["source_commit"], "recording_binary_sha256": record["binary_sha256"],
            "provider": "autosar-e2e", "provider_version": PROVIDER_VERSION,
            "independent_crc": "CPython binascii.crc_hqx", "observations": observed,
            "qualification_asserted": False, "control_authority": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", type=Path)
    opt = parser.parse_args()
    print(json.dumps(check_recording(load(opt.recording)), sort_keys=True))


if __name__ == "__main__":
    main()
