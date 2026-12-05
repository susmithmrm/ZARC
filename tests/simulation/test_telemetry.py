# SPDX-License-Identifier: MIT
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from engineering.simulation.telemetry import events
from tests.simulation.test_provider import synthetic

class TelemetryTests(unittest.TestCase):
    def test_replay_and_fail_closed(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/"body.uart"
            p.write_bytes(synthetic("body"))
            records=list(events(p,False))
            self.assertEqual(len(records),3)
            self.assertEqual(records[1]["duty"],50)
            self.assertEqual(records[0]["mode"],"RECORDED_REPLAY")
            self.assertEqual(records[0]["quality"],"UNVERIFIED_OBSERVATION")
            p.write_bytes(synthetic("body").replace(b"ZARC-VEH DONE body",b""))
            with self.assertRaises(ValueError): list(events(p,False))
    def test_live_mode_is_explicit(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/"body.uart"
            p.write_bytes(synthetic("body"))
            self.assertEqual(list(events(p,True))[0]["mode"],"LIVE_CAPTURE")
