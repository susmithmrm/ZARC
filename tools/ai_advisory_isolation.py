# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Observe actual host-reference C execution beside a synthetic advisory sidecar."""
import argparse
from concurrent.futures import ThreadPoolExecutor, TimeoutError
import json
from pathlib import Path
import subprocess
import threading

from ai_advisory_contract import CHANNELS, SCHEMA, assess_advice
from reference_lab import run as run_controller

EPOCHS = {"local": "1" * 32, "external": "2" * 32}
SCENARIOS = ("nominal", "invalid")
CONTRACT_MODES = {
    "valid": ("USABLE_ADVICE", "REVIEW_SAMPLE"),
    "low_confidence": ("LOW_CONFIDENCE", None),
    "malformed": ("UNAVAILABLE", None),
    "expired": ("UNAVAILABLE", None),
}
OTHER_MODES = {
    "disabled": ("DISABLED", None),
    "unavailable": ("PROVIDER_UNAVAILABLE", None),
    "provider_failure": ("PROVIDER_FAILED", None),
    "timed_out": ("TIMED_OUT", None),
    "overloaded": ("OVERLOADED", None),
}
EXPECTED = CONTRACT_MODES | OTHER_MODES


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def result(status):
    return {"status": status, "value": None, "advisory_only": True, "reason": None}


def make_output(now, mode):
    provider, digest = CHANNELS["local"]
    packet = dict(allocation="local", provider=provider, model_digest=digest,
                  epoch=EPOCHS["local"], schema=SCHEMA, generated_ms=now,
                  valid_until_ms=now + 10, confidence_permille=800,
                  semantics="ADVISORY_ONLY", advice="REVIEW_SAMPLE")
    if mode == "expired":
        packet.update(generated_ms=now - 2, valid_until_ms=now - 1)
    if mode == "low_confidence":
        packet["confidence_permille"] = 699
    if mode == "malformed":
        del packet["model_digest"]
    return packet


def observe(record, mode):
    if mode == "disabled":
        return result("DISABLED")
    if mode == "unavailable":
        return result("PROVIDER_UNAVAILABLE")
    now = record["frames"][-1]["now_ms"]
    if mode == "provider_failure":
        try:
            raise ConnectionError("synthetic provider unavailable during inference")
        except ConnectionError:
            return result("PROVIDER_FAILED")
    return assess_advice(make_output(now, mode), now, EPOCHS)


class OneSlot:
    """One bounded advisory job, held until explicit drain; never wired to control."""
    def __init__(self, executor):
        self.executor = executor
        self.job = None

    def offer(self, function):
        if self.job is not None:
            return False
        self.job = self.executor.submit(function)
        return True

    def outcome(self, deadline_seconds):
        require(self.job is not None, "no pending job")
        try:
            return self.job.result(timeout=deadline_seconds)
        except TimeoutError:
            return result("TIMED_OUT")

    def drain(self):
        self.job.result(timeout=5)
        self.job = None


def run_blocked(binary, scenario):
    started, release = threading.Event(), threading.Event()

    def blocked_provider():
        started.set()
        if not release.wait(10):
            raise RuntimeError("fixture watchdog expired")
        return result("DISCARDED_AFTER_TIMEOUT")

    def must_not_admit():
        raise AssertionError("overflow job executed")

    with ThreadPoolExecutor(max_workers=1) as executor:
        sidecar = OneSlot(executor)
        require(sidecar.offer(blocked_provider), "fixture admission failed")
        try:
            require(started.wait(5), "worker did not start")
            full = not sidecar.offer(must_not_admit)
            require(full, "a full sidecar admitted another job")
            record = run_controller(binary, scenario)
            require(not sidecar.job.done(), "controller did not finish beside a blocked worker")
            timeout = sidecar.outcome(0.01)
            require(timeout["status"] == "TIMED_OUT", "blocked worker did not time out")
        finally:
            release.set()
        sidecar.drain()  # Discard late fixture response, never publish it.
    return record, timeout, result("OVERLOADED")


def run(binary):
    evidence = []
    for scenario in SCENARIOS:
        baseline = run_controller(binary, scenario)
        verdicts = {}
        for mode in ("disabled", "unavailable", "provider_failure", *CONTRACT_MODES):
            record = run_controller(binary, scenario)
            verdicts[mode] = observe(record, mode)
            require(record == baseline, f"host controller record changed: {scenario}/{mode}")
        record, verdicts["timed_out"], verdicts["overloaded"] = run_blocked(binary, scenario)
        require(record == baseline, f"host controller record changed: {scenario}/blocked")
        require(set(verdicts) == EXPECTED.keys(), "advisory scenario coverage mismatch")
        for mode, verdict in verdicts.items():
            require((verdict["status"], verdict["value"]) == EXPECTED[mode]
                    and verdict["advisory_only"] is True, f"wrong advisory disposition: {mode}")
        evidence.append({"scenario": scenario, "host_controller_record": baseline,
                         "controller_record_equal_in_all_modes": True,
                         "controller_completed_while_provider_blocked": True,
                         "advisory_verdicts": verdicts})
    return {"schema": 1, "profile": "host-C-and-offline-synthetic-advisory",
            "qualification_asserted": False, "cases": evidence}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(run(args.binary), sort_keys=True, indent=2))
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        parser.exit(1, str(error) + "\n")


if __name__ == "__main__":
    main()
