# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Synthetic factory verification records. This does not provision devices."""
from dataclasses import dataclass
import re


def identifier(value):
    return type(value) is str and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", value) is not None


def digest(value):
    return type(value) is str and re.fullmatch(r"[0-9a-f]{64}", value) is not None


@dataclass(frozen=True)
class Product:
    part: str
    firmware_sha256: str
    configuration_sha256: str
    mandatory_tests: tuple[str, ...]


@dataclass(frozen=True)
class Observation:
    source: str
    serial: str
    part: str
    firmware_sha256: str
    configuration_sha256: str
    outcomes: tuple[tuple[str, str], ...]
    replaces: str | None = None


@dataclass(frozen=True)
class Record:
    expected: Product
    observed: Observation
    disposition: str
    findings: tuple[str, ...]


class FactoryFixture:
    """Single-station, in-memory fixture scoped to a single exact product."""

    def __init__(self, expected: Product):
        if (
            not identifier(expected.part)
            or not digest(expected.firmware_sha256)
            or not digest(expected.configuration_sha256)
            or type(expected.mandatory_tests) is not tuple
            or not 1 <= len(expected.mandatory_tests) <= 32
            or not all(identifier(name) for name in expected.mandatory_tests)
            or len(set(expected.mandatory_tests)) != len(expected.mandatory_tests)
        ):
            raise ValueError("invalid expected product")
        self._expected = expected
        self._accepted: set[str] = set()
        self._retired: set[str] = set()

    def verify(self, record: Observation) -> Record:
        if (
            not all(identifier(value) for value in (record.source, record.serial, record.part))
            or not digest(record.firmware_sha256)
            or not digest(record.configuration_sha256)
            or type(record.outcomes) is not tuple
            or len(record.outcomes) > 32
            or (record.replaces is not None and not identifier(record.replaces))
        ):
            raise ValueError("malformed fixture observation")
        outcomes: dict[str, str] = {}
        for pair in record.outcomes:
            if (
                type(pair) is not tuple
                or len(pair) != 2
                or not identifier(pair[0])
                or pair[1] not in ("PASS", "FAIL", "NOT_RUN")
            ):
                raise ValueError("malformed test outcome")
            if pair[0] in outcomes:
                raise ValueError("duplicate test outcome")
            outcomes[pair[0]] = pair[1]

        expected = self._expected
        findings = [
            code
            for code, matches in (
                ("PART_MISMATCH", record.part == expected.part),
                ("FIRMWARE_MISMATCH", record.firmware_sha256 == expected.firmware_sha256),
                ("CONFIGURATION_MISMATCH", record.configuration_sha256 == expected.configuration_sha256),
                ("DUPLICATE_SERIAL", record.serial not in self._accepted),
                (
                    "UNKNOWN_TEST",
                    all(name in expected.mandatory_tests for name in outcomes),
                ),
                (
                    "INVALID_PREDECESSOR",
                    record.replaces is None
                    or (record.replaces in self._accepted and record.replaces not in self._retired),
                ),
            )
            if not matches
        ]
        for name in expected.mandatory_tests:
            if outcomes.get(name) != "PASS":
                findings.append(f"REQUIRED_TEST_{outcomes.get(name, 'MISSING')}:{name}")

        if not findings:
            self._accepted.add(record.serial)
            if record.replaces is not None:
                self._retired.add(record.replaces)
        return Record(expected, record, "UNRESOLVED" if findings else "FIXTURE_VERIFIED", tuple(findings))
