# SPDX-License-Identifier: MIT
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from tests.simulation.test_provider import synthetic
from engineering.simulation.provider import ROLES
from engineering.simulation.multi_telemetry import stream

class MultiTests(unittest.TestCase):
    def test_explicit_clock_domains_and_lifecycle(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)
            for role in ROLES:(p/f"{role}.uart").write_bytes(synthetic(role))
            rows=list(stream(p,"baseline",False))
            self.assertEqual(len([r for r in rows if r["observation"] is not None]),12)
            self.assertEqual({r["clock_domain"] for r in rows},{role+".device-uptime" for role in ROLES})
            self.assertTrue(all(not r["reverse_authority"] for r in rows))
            self.assertEqual(sum(r["lifecycle"]=="REJECTED_MALFORMED_FIXTURE" for r in rows),1)
    def test_wrong_variant_or_missing_role_fails(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)
            for role in ROLES:(p/f"{role}.uart").write_bytes(synthetic(role))
            with self.assertRaises(ValueError):list(stream(p,"revised",False))
            (p/"observer.uart").unlink()
            with self.assertRaises(ValueError):list(stream(p,"baseline",False))
