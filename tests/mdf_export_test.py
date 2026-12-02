"""Candidate CON-033 export tests: validation and optional real MDF round trip."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "lab"))
from mdf_export import export_mdf, parse_recording, QUALITY

ROUNDTRIP = "--mdf-roundtrip" in sys.argv
if ROUNDTRIP:
    sys.argv.remove("--mdf-roundtrip")


def fixture():
    def frame(tick, value, quality):
        return {"schema": 2, "provenance": "external_bench_observation",
                "channels": [{"id": "BENCH-001", "unit": "V", "value": value,
                              "quality": quality, "captured_at_ms": tick,
                              "source": "synthetic test fixture"}]}
    return {"schema": 3, "provenance": "recorded_bench_observations",
            "frames": [frame(1700000000000, 12.4, "VALID"),
                       frame(1700000000100, 12.3, "FAULT")]}


def raw(record):
    return json.dumps(record).encode("utf-8")


class RecordingValidationTests(unittest.TestCase):
    def test_exact_capture_and_quality(self):
        record = fixture()
        record["frames"].insert(1, copy.deepcopy(record["frames"][0]))
        rows = parse_recording(raw(record))["BENCH-001"]
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1]["quality"], "FAULT")
        self.assertEqual(rows[1]["captured_at_ms"], 1700000000100)

    def test_reject_unsupported_data(self):
        for key, value in (("unit", "A"), ("id", "UNKNOWN"),
                           ("value", 100), ("value", True), ("quality", "PASS"),
                           ("captured_at_ms", -1), ("source", "")):
            with self.subTest(key=key, value=value):
                record = fixture()
                record["frames"][0]["channels"][0][key] = value
                with self.assertRaises(ValueError):
                    parse_recording(raw(record))
        for mutate in (
            lambda r: r.update(provenance="physical_qualified"),
            lambda r: r["frames"][0]["channels"][0].update(extra="unsupported"),
            lambda r: r["frames"][0]["channels"].append(r["frames"][0]["channels"][0]),
            lambda r: r["frames"][1]["channels"][0].update(captured_at_ms=0),
            lambda r: r["frames"][1]["channels"][0].update(captured_at_ms=1700000000000),
            lambda r: r["frames"][1]["channels"][0].update(source="different"),
            lambda r: r.update(frames=r["frames"] * 61),
        ):
            record = fixture()
            mutate(record)
            with self.assertRaises(ValueError):
                parse_recording(raw(record))

    def test_reject_overwrite_and_invalid_extension(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "existing.mf4"
            output.write_bytes(b"keep")
            with self.assertRaises(ValueError):
                export_mdf(raw(fixture()), output)
            self.assertEqual(output.read_bytes(), b"keep")
            with self.assertRaises(ValueError):
                export_mdf(raw(fixture()), Path(tmp) / "bad.txt")

    @unittest.skipUnless(ROUNDTRIP, "optional provider test; pass --mdf-roundtrip")
    def test_actual_mdf_roundtrip(self):
        import numpy as np
        from asammdf import MDF
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "recording.mf4"
            result = export_mdf(raw(fixture()), output)
            self.assertFalse(result["qualification_asserted"])
            self.assertEqual(result["samples"], 2)
            self.assertEqual(output.read_bytes()[:8], b"MDF     ")
            with MDF(output) as mdf:
                self.assertEqual(mdf.version, "4.10")
                voltage = mdf.get("BENCH-001")
                np.testing.assert_allclose(voltage.samples, [12.4, 12.3])
                np.testing.assert_allclose(voltage.timestamps, [0.0, 0.1])
                self.assertEqual(voltage.unit, "V")
                self.assertIn("producer_declared_bench_recording", voltage.comment)
                np.testing.assert_array_equal(mdf.get("BENCH-001_quality").samples,
                                              [QUALITY["VALID"], QUALITY["FAULT"]])
                np.testing.assert_array_equal(mdf.get("BENCH-001_epoch_ms").samples,
                                              [1700000000000, 1700000000100])


if __name__ == "__main__":
    unittest.main()
