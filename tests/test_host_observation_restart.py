# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Drive two actual process incarnations over private stdio pipes."""
from contextlib import contextmanager
import json
from pathlib import Path
import select
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORKER = [sys.executable, "-B", str(ROOT / "tools" / "host_observation_session.py")]


@contextmanager
def worker():
    with subprocess.Popen(WORKER, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as child:
        try:
            yield child
        finally:
            if child.poll() is None:
                child.kill()
                child.wait(timeout=3)


def raw_exchange(child, data):
    child.stdin.write(data)
    child.stdin.flush()
    ready, _, _ = select.select([child.stdout], [], [], 3)
    if not ready:
        raise TimeoutError("host observation subprocess failed to answer")
    response = child.stdout.readline(1025)
    if not response or not response.endswith(b"\n"):
        raise ValueError("host response missing or unframed")
    return json.loads(response)


def exchange(child, op, **args):
    return raw_exchange(child, json.dumps({"op": op, **args}).encode() + b"\n")


def observe(child, epoch, sequence, values):
    return exchange(child, "observe", epoch=epoch, sequence=sequence,
                    logical_ms=sequence * 10, values=values)


class HostRestart(unittest.TestCase):
    def assert_unavailable(self, child, status="UNAVAILABLE"):
        snapshot = exchange(child, "snapshot")
        self.assertEqual(snapshot["status"], status)
        self.assertIsNone(snapshot["generation"])
        self.assertIsNone(snapshot["values"])

    def test_abrupt_restart_requires_new_epoch_and_complete_observation(self):
        old_values = {"temperature": 25_000, "quality": 1}
        new_values = {"temperature": 40_000, "quality": 1}
        with worker() as original:
            self.assert_unavailable(original)
            hello = exchange(original, "hello")
            self.assertEqual(hello["status"], "ADMITTED")
            old = hello["epoch"]
            self.assertEqual(observe(original, old, 8, old_values)["status"], "OBSERVED")
            previous = exchange(original, "snapshot")
            self.assertEqual(previous["values"], old_values)
            self.assertEqual(previous["generation"], 8)
            original.kill()
            self.assertLess(original.wait(timeout=3), 0)

        with worker() as restarted:
            self.assert_unavailable(restarted)
            self.assertEqual(observe(restarted, old, 9, old_values)["status"], "UNAVAILABLE")
            hello = exchange(restarted, "hello")
            self.assertEqual(hello["status"], "ADMITTED")
            fresh = hello["epoch"]
            self.assertNotEqual(fresh, old)
            self.assert_unavailable(restarted)
            self.assertEqual(observe(restarted, old, 9, old_values)["status"], "UNADMITTED_EPOCH")
            self.assert_unavailable(restarted)
            self.assertEqual(observe(restarted, fresh, 0, {"quality": 1})["status"], "INCOMPLETE")
            self.assert_unavailable(restarted, "INCOMPLETE")
            self.assertEqual(observe(restarted, fresh, 1, new_values)["status"], "OBSERVED")
            self.assertEqual(exchange(restarted, "hello"), hello)
            valid = exchange(restarted, "snapshot")
            self.assertEqual((valid["generation"], valid["values"]), (1, new_values))
        print("ZARC_HOST_RESTART_OK killed=1 distinct_session=1 old_refused=1 partial_refused=1 fresh=1")

    def test_invalid_framing_is_bounded(self):
        with worker() as child:
            self.assertEqual(raw_exchange(child, b'{"op":"hello","op":"snapshot"}\n'),
                             {"status": "INVALID_REQUEST"})
            self.assert_unavailable(child)
            self.assertEqual(raw_exchange(child, b"x" * 1025 + b"\n"),
                             {"status": "INVALID_FRAME"})
            self.assertEqual(child.wait(timeout=3), 2)


if __name__ == "__main__":
    unittest.main()
