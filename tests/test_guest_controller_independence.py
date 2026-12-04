# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Compare live C reference traces with and without a guest restart."""
from contextlib import contextmanager
import select
import subprocess
import sys
import unittest

from test_host_observation_restart import exchange, observe, worker

BINARY = sys.argv.pop(1)
EXPECTED = [(0, 20_000, 0, 0), (1, 33_000, 0, 0), (2, 43_000, 1000, 0)]


@contextmanager
def controller():
    with subprocess.Popen([BINARY], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as child:
        try:
            yield child
        finally:
            if child.poll() is None:
                child.kill()
                child.wait(timeout=3)


class GuestIndependence(unittest.TestCase):
    def step(self, control):
        self.assertIsNone(control.poll(), "controller process must already be running")
        control.stdin.write(b"next\n")
        control.stdin.flush()
        ready, _, _ = select.select([control.stdout], [], [], 3)
        self.assertTrue(ready, "controller process did not emit an observation")
        row = control.stdout.readline(128)
        self.assertTrue(row.endswith(b"\n"), f"unexpected controller output: {row!r}")
        result = tuple(map(int, row.split()))
        self.assertEqual(len(result), 4)
        return result

    def send_to_guest(self, guest, epoch, row):
        generation, temperature, _, _ = row
        values = {"temperature": temperature, "quality": 1}
        self.assertEqual(observe(guest, epoch, generation, values)["status"], "OBSERVED")
        snapshot = exchange(guest, "snapshot")
        self.assertEqual((snapshot["generation"], snapshot["values"]), (generation, values))

    def test_guest_restart_does_not_change_live_reference_trace(self):
        with controller() as control, worker() as guest:
            epoch = exchange(guest, "hello")["epoch"]
            baseline = []
            for _ in EXPECTED:
                row = self.step(control)
                baseline.append(row)
                self.send_to_guest(guest, epoch, row)
            self.assertEqual(control.wait(timeout=3), 0)

        with controller() as control:
            interrupted = []
            with worker() as guest:
                old_epoch = exchange(guest, "hello")["epoch"]
                interrupted.append(self.step(control))
                self.send_to_guest(guest, old_epoch, interrupted[-1])
                guest.kill()
                self.assertLess(guest.wait(timeout=3), 0)
            # This midpoint depends on hysteresis state: a reinitialization
            # would incorrectly change simulated demand from zero to 1000.
            interrupted.append(self.step(control))
            with worker() as replacement:
                self.assertEqual(exchange(replacement, "snapshot")["status"], "UNAVAILABLE")
                epoch = exchange(replacement, "hello")["epoch"]
                self.assertNotEqual(epoch, old_epoch)
                self.assertEqual(exchange(replacement, "snapshot")["status"], "UNAVAILABLE")
                interrupted.append(self.step(control))
                self.send_to_guest(replacement, epoch, interrupted[-1])
            self.assertEqual(control.wait(timeout=3), 0)

        self.assertEqual(baseline, EXPECTED)
        self.assertEqual(interrupted, baseline)
        for tag, trace in (("baseline", baseline), ("interrupted", interrupted)):
            for generation, temp, demand, fault in trace:
                print(f"{tag} generation={generation} temp={temp} sim_demand={demand} fault={fault}")
        print("ZARC_GUEST_RESTART_OK actual_kill=1 same_trace=1 same_controller=1 unavailable=1")


if __name__ == "__main__":
    unittest.main()
