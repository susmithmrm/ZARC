# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Exercise bounded readiness with actual local child processes and pipes."""
from contextlib import ExitStack, contextmanager
from pathlib import Path
import subprocess
import sys
import time
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from guest_readiness import collect

GUEST = """import os, sys, time
mode = sys.argv[1]
if mode == 'closed':
    sys.exit(0)
if mode == 'silent':
    time.sleep(10)
    sys.exit(0)
if mode == 'stale':
    os.write(1, b'READY 6\\n')
elif mode == 'oversized':
    os.write(1, b'X' * 65)
elif mode == 'split':
    os.write(1, b'RE')
    time.sleep(.02)
    os.write(1, b'ADY 7\\n')
else:
    os.write(1, b'READY 7\\n')
"""


@contextmanager
def guests(**inventory):
    with ExitStack() as stack:
        children = {
            name: stack.enter_context(subprocess.Popen(
                [sys.executable, "-B", "-c", GUEST, mode], stdout=subprocess.PIPE))
            for name, mode in inventory.items()
        }
        try:
            yield {name: proc.stdout for name, proc in children.items()}
        finally:
            for proc in children.values():
                if proc.poll() is None:
                    proc.kill()
            for proc in children.values():
                proc.wait(timeout=3)


class GuestReadinessTests(unittest.TestCase):
    def test_all_ready_including_split_pipe_reply(self):
        with guests(display="ready", logger="split") as streams:
            self.assertEqual(collect(streams, 7, 1000), {
                "disposition": "READY", "guests": {"display": "READY", "logger": "READY"},
            })

    def test_shared_deadline_preserves_hold(self):
        with guests(display="ready", logger="silent", recorder="silent") as streams:
            started = time.monotonic()
            result = collect(streams, 7, 500)
            elapsed = time.monotonic() - started
            self.assertEqual(result, {"disposition": "HOLD", "guests": {
                "display": "READY", "logger": "MISSING", "recorder": "MISSING",
            }})
            self.assertGreaterEqual(elapsed, .48)
            self.assertLess(elapsed, 2.0)
            print("ZARC_GUEST_READINESS_OK ready=1 missing=2 disposition=HOLD shared_deadline=1")

    def test_stale_oversized_and_closed_responses_do_not_count(self):
        with guests(stale="stale", invalid="oversized", exited="closed") as streams:
            self.assertEqual(collect(streams, 7, 1000), {"disposition": "HOLD", "guests": {
                "stale": "REFUSED", "invalid": "REFUSED", "exited": "CLOSED",
            }})

    def test_one_stream_cannot_count_for_two_guests(self):
        with guests(display="ready") as streams:
            with self.assertRaisesRegex(ValueError, "distinct"):
                collect({"first": streams["display"], "second": streams["display"]}, 7, 1000)


if __name__ == "__main__":
    unittest.main()
