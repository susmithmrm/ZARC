# Copyright (c) 2026 Susmith Manalil Radhakrishnan. SPDX-License-Identifier: MIT.
"""Bounded, cross-platform controller startup and subprocess cleanup."""
from collections import deque
import math
import queue
import subprocess
import threading
import time

_MAX_LINE = 4096
_MAX_DIAGNOSTICS = 32


class ProcessStartupError(RuntimeError):
    """Controller did not publish a usable port before the deadline."""


def _drain(stream, lines, diagnostics, name):
    try:
        while True:
            line = stream.readline(_MAX_LINE + 1)
            if not line:
                break
            text = line.rstrip("\r\n")
            if len(text) > _MAX_LINE:
                text = text[:_MAX_LINE] + "..."
            diagnostics.append(f"{name}: {text}")
            if lines is not None:
                try:
                    lines.put_nowait(text)
                except queue.Full:
                    pass
    except (OSError, ValueError) as error:
        diagnostics.append(f"{name}: reader stopped: {error}")
    finally:
        if lines is not None:
            try:
                lines.put_nowait(None)
            except queue.Full:
                pass


def cleanup_process(process, timeout=3.0):
    """Terminate and reap a child without an unbounded wait."""
    if (type(timeout) not in (int, float) or not math.isfinite(timeout)
            or timeout <= 0):
        raise ValueError("cleanup timeout must be positive and finite")
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            process.kill()
            try:
                process.wait(timeout=timeout)
            except subprocess.TimeoutExpired as error:
                raise TimeoutError("child did not exit after kill") from error


class ControllerProcess:
    """A started controller with bounded readiness and owned reader threads."""

    def __init__(self, process, port, lines, diagnostics, threads):
        self.process = process
        self.port = port
        self._lines = lines
        self._diagnostics = diagnostics
        self._threads = threads
        self._closed = False

    def diagnostics(self):
        return "\n".join(self._diagnostics)

    def close(self):
        if self._closed:
            return
        try:
            cleanup_process(self.process)
        finally:
            for thread in self._threads:
                thread.join(timeout=1)
            for stream in (self.process.stdout, self.process.stderr):
                if stream is not None and not stream.closed:
                    stream.close()
        self._closed = True


def start_controller(command, *, timeout=5.0):
    """Start a controller and wait for its decimal loopback-port announcement.

    Daemon readers continuously drain both pipes with bounded line and queue
    sizes. Failure includes captured diagnostics and always reaps the child.
    The caller owns the returned handle and must close it in a finally block.
    """
    if (type(timeout) not in (int, float) or not math.isfinite(timeout)
            or timeout <= 0):
        raise ValueError("startup timeout must be positive and finite")
    process = subprocess.Popen(command, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, text=True, bufsize=1)
    lines = queue.Queue(maxsize=16)
    diagnostics = deque(maxlen=_MAX_DIAGNOSTICS)
    threads = []
    for stream, output, name in ((process.stdout, lines, "stdout"),
                                 (process.stderr, None, "stderr")):
        thread = threading.Thread(target=_drain,
                                  args=(stream, output, diagnostics, name),
                                  name=f"zarc-{name}-reader", daemon=True)
        thread.start()
        threads.append(thread)
    handle = ControllerProcess(process, None, lines, diagnostics, threads)
    deadline = time.monotonic() + timeout
    try:
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("controller readiness deadline exceeded")
            try:
                line = lines.get(timeout=min(remaining, 0.1))
            except queue.Empty:
                if process.poll() is not None:
                    try:
                        line = lines.get(timeout=0.05)
                    except queue.Empty as error:
                        raise RuntimeError(
                            f"controller exited with status {process.returncode}"
                        ) from error
                else:
                    continue
            if line is None:
                raise RuntimeError(
                    f"controller closed stdout with status {process.returncode}"
                )
            if not line or not line.isascii() or not line.isdecimal():
                continue
            port = int(line)
            if not 1 <= port <= 65535:
                raise ValueError(f"controller published invalid port {port}")
            handle.port = port
            return handle
    except BaseException as error:
        try:
            handle.close()
        except Exception as cleanup_error:
            diagnostics.append(f"cleanup: {cleanup_error}")
        detail = handle.diagnostics() or "<none>"
        raise ProcessStartupError(
            f"controller startup failed: {error}; returncode={process.returncode}; "
            f"diagnostics:\n{detail}"
        ) from error
