# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from recording_stream import RecordingReplay, canonical
from reference_lab import run
from transport_overhead import REPEATS, measure


class OverheadTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = run(BINARY, "nominal")

    def test_exact_application_byte_and_queue_accounting(self):
        report = measure(self.record, 5, 100000)
        wire = report["bytes_per_exchange"]
        frames = [canonical(frame) for frame in self.record["frames"]]
        self.assertEqual(report["recording_sha256"], RecordingReplay(self.record).identity)
        self.assertEqual(wire["canonical_frame_payload"], sum(map(len, frames)))
        self.assertEqual(wire["sse_body"], len(RecordingReplay(self.record).stream()))
        self.assertEqual(wire["sse_envelope"], wire["sse_body"] - wire["canonical_frame_payload"])
        self.assertEqual(wire["http_total"], wire["request"] + wire["response_headers"] + wire["sse_body"])
        self.assertEqual(report["model"]["offered_app_bytes_per_second"], 5 * wire["http_total"])
        self.assertEqual(report["queue_fixture"]["queued_payload_extent_bytes"], 2 * max(map(len, frames)))
        self.assertEqual((report["queue_fixture"]["accepted"], report["queue_fixture"]["refused_full"],
                          report["queue_fixture"]["delivered"]), (2, 1, 2))
        for samples in report["local_processing_ns"].values():
            self.assertEqual(len(samples), REPEATS)
            self.assertTrue(all(type(sample) is int and sample >= 0 for sample in samples))

    def test_model_excess_visible_and_invalid_limits_refused(self):
        model = measure(self.record, 7, 99)["model"]
        self.assertGreater(model["app_budget_utilization_permille_ceiling"], 1000)
        use = model["app_budget_utilization_permille_ceiling"]
        numerator = model["offered_app_bytes_per_second"] * 1000
        self.assertLess((use - 1) * 99, numerator)
        self.assertGreaterEqual(use * 99, numerator)
        for hz, budget in ((False, 99), (1, 0), (1001, 9)):
            with self.assertRaises(ValueError):
                measure(self.record, hz, budget)


if __name__ == "__main__":
    BINARY = Path(sys.argv.pop(1))
    unittest.main()
