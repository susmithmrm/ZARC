# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Bounded local readiness aggregation; does not shut down any guest."""
import re
import selectors
import time
import os

NAME = re.compile(r"[a-z][a-z0-9-]{0,31}")
LIMIT = 64
MAX_GUESTS = 8


def collect(readers, epoch, budget_ms):
    if (type(readers) is not dict or not 1 <= len(readers) <= MAX_GUESTS or
            not all(type(name) is str and NAME.fullmatch(name) for name in readers)):
        raise ValueError("invalid guest inventory")
    if type(epoch) is not int or not 0 <= epoch < 2**64:
        raise ValueError("invalid readiness epoch")
    if type(budget_ms) is not int or not 1 <= budget_ms <= 5000:
        raise ValueError("invalid timeout")
    fds = {name: stream.fileno() for name, stream in readers.items()}
    if len(set(fds.values())) != len(fds):
        raise ValueError("guest streams must be distinct")
    expected = f"READY {epoch}\n".encode()
    responses = dict.fromkeys(readers, "MISSING")
    buffer = {name: bytearray() for name in readers}
    deadline = time.monotonic_ns() + budget_ms * 1_000_000
    with selectors.DefaultSelector() as selector:
        for name, fd in fds.items():
            selector.register(fd, selectors.EVENT_READ, name)
        while selector.get_map():
            remaining_ns = deadline - time.monotonic_ns()
            if remaining_ns <= 0:
                break
            for key, _ in selector.select(remaining_ns / 1_000_000_000):
                if time.monotonic_ns() >= deadline:
                    break
                name = key.data
                partial = buffer[name]
                data = os.read(key.fd, LIMIT + 1 - len(partial))
                if time.monotonic_ns() >= deadline:
                    break
                partial.extend(data)
                if bytes(partial) == expected:
                    responses[name] = "READY"
                elif len(partial) > LIMIT or b"\n" in partial:
                    responses[name] = "REFUSED"
                elif not data:
                    responses[name] = "CLOSED"
                else:
                    continue
                selector.unregister(key.fd)
    return {
        "disposition": "READY" if all(v == "READY" for v in responses.values()) else "HOLD",
        "guests": responses,
    }
