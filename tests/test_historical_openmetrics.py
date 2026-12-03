# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT

from decimal import Decimal
from importlib.metadata import version
import json
from pathlib import Path
import subprocess
import sys
import unittest

from prometheus_client.openmetrics.parser import text_string_to_metric_families

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "historical_openmetrics.py"
PROFILE = "zarc-historical-openmetrics-v1"
PEER_VERSION = "0.22.1"
BASE_FIELDS = ("fixture_input_quality", "observation_generation")
TEMPERATURE = "reported_temperature_celsius"


class IndependentReaderTests(unittest.TestCase):
    def run_export(self, record, target, generation, profile=PROFILE):
        return subprocess.run([sys.executable, str(SCRIPT), str(record), str(target),
                               "--generation", str(generation), "--profile", profile],
                              capture_output=True, timeout=5)

    def decode(self, target):
        self.assertEqual(version("prometheus-client"), PEER_VERSION)
        payload = target.read_text(encoding="ascii")
        self.assertTrue(payload.endswith("# EOF\n"))
        fields = {}
        for family in text_string_to_metric_families(payload):
            self.assertEqual(family.type, "gauge")
            self.assertEqual(len(family.samples), 1)
            sample = family.samples[0]
            self.assertEqual(sample.labels, {"mode": "recorded-fixture"})
            self.assertIsNone(sample.timestamp)
            self.assertTrue(sample.name.startswith("zarc_historical_"))
            field = sample.name.removeprefix("zarc_historical_")
            self.assertNotIn(field, fields)
            fields[field] = Decimal(str(sample.value))
        return fields

    def test_exact_quality_and_absence_against_actual_recording(self):
        record = json.loads(RECORDING.read_text())
        self.assertEqual(record["scenario"], "invalid")
        for generation in (2, 3, 4):
            with self.subTest(generation=generation):
                target = OUT / f"generation-{generation}.om"
                result = self.run_export(RECORDING, target, generation)
                self.assertEqual(result.returncode, 0, result.stderr)
                decoded = self.decode(target)
                frame = record["frames"][generation]
                self.assertEqual(decoded[BASE_FIELDS[0]], frame["input_quality"])
                self.assertEqual(decoded[BASE_FIELDS[1]], frame["generation"])
                if frame["input_quality"] == 1:
                    self.assertEqual(set(decoded), {*BASE_FIELDS, TEMPERATURE})
                    self.assertEqual(decoded[TEMPERATURE], Decimal(frame["temperature_mc"]).scaleb(-3))
                else:
                    self.assertEqual(set(decoded), set(BASE_FIELDS))
        (OUT / "peer.json").write_text(json.dumps({
            "profile": PROFILE, "protocol": "OpenMetrics text 1.0.0",
            "placement": "optional-host-offline", "authority": "historical-read-only",
            "peer": "prometheus-client", "peer_version": PEER_VERSION,
            "source_commit": record["source_commit"], "binary_sha256": record["binary_sha256"],
            "checks": ["typed gauge reader", "unit scaling", "unavailable value omitted",
                       "separate generations do not retain unavailable value"],
            "control_authority": False, "qualification_asserted": False,
        }, sort_keys=True) + "\n", encoding="ascii")

    def test_unknown_profile_and_unavailable_generation_do_not_export(self):
        for generation, profile in ((2, "future"), (99, PROFILE)):
            with self.subTest(generation=generation):
                target = OUT / f"refused-{generation}.om"
                result = self.run_export(RECORDING, target, generation, profile)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(target.exists())


if __name__ == "__main__":
    RECORDING, OUT = (Path(arg) for arg in sys.argv[1:3])
    del sys.argv[1:3]
    unittest.main()
