# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from recording_csv_peer import AUTHORITY, PEER_VERSION, PROFILE, canonical, export, identity, verify
from reference_lab import run


class CsvPeerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.invalid = run(BINARY, "invalid")
        cls.nominal = run(BINARY, "nominal")

    def test_exact_native_projection_and_refused_cross_recording(self):
        with TemporaryDirectory() as work:
            folder = Path(work)
            first, second = folder / "first", folder / "second"
            export(self.invalid, first)
            report = verify(self.invalid, first)
            self.assertEqual(report["profile"], PROFILE)
            self.assertEqual(report["peer_version"], PEER_VERSION)
            self.assertEqual(report["rows"], 5)
            self.assertEqual(report["observations_withheld_for_quality"], 1)
            self.assertIn(b"3,30,0,,3\r\n", (first / "observations.csv").read_bytes())
            self.assertEqual(report["authority"], AUTHORITY)
            self.assertFalse(report["current_measurement"])
            self.assertFalse(report["control_authority"])
            with self.assertRaises(FileExistsError):
                export(self.nominal, first)
            export(self.nominal, second)
            reopened = verify(self.nominal, second)
            self.assertEqual(reopened["observations_withheld_for_quality"], 0)
            self.assertNotEqual(report["recording_sha256"], reopened["recording_sha256"])
            with self.assertRaisesRegex(ValueError, "identity"):
                verify(self.invalid, second)

    def test_refused_version_and_semantic_mismatch_even_with_fresh_digest(self):
        with TemporaryDirectory() as work:
            folder = Path(work) / "exchange"
            export(self.invalid, folder)
            index, data = folder / "manifest.json", folder / "observations.csv"
            manifest = json.loads(index.read_bytes())
            index.write_bytes(canonical({**manifest, "profile": PROFILE + "-other"}) + b"\n")
            with self.assertRaisesRegex(ValueError, "unsupported CSV profile"):
                verify(self.invalid, folder)
            payload = data.read_bytes()
            changed = payload.replace(b"3,30,0,,3", b"3,30,0,35000,3")
            self.assertNotEqual(changed, payload)
            data.write_bytes(changed)
            index.write_bytes(canonical({**manifest, "artifact_sha256": identity(changed)}) + b"\n")
            with self.assertRaisesRegex(ValueError, "peer observation semantics"):
                verify(self.invalid, folder)


if __name__ == "__main__":
    BINARY = Path(sys.argv.pop(1))
    unittest.main()
