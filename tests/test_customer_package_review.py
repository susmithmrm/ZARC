# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from lab_recording import loads
from customer_package_review import CANONICAL, FIXTURE, QUALITY_INPUTS, package, requirement_links


class CustomerReviewTest(unittest.TestCase):
    def setUp(self):
        self.canonical = (ROOT / CANONICAL).read_bytes()
        self.links = requirement_links(self.canonical)
        self.composition = loads((ROOT / FIXTURE / "composition.json").read_text())
        self.license = (ROOT / "LICENSE").read_bytes()
        self.source = loads((ROOT / FIXTURE / "source-packet.json").read_text())
        self.sink = loads((ROOT / FIXTURE / "sink-packet.json").read_text())

    def test_exact_fixtures_bind_individually_without_decision(self):
        a = package("source", self.source, self.composition, self.license, self.links)
        b = package("sink", self.sink, self.composition, self.license, self.links)
        self.assertNotEqual(a["controlled_record"]["clause"], b["controlled_record"]["clause"])
        for output in (a, b):
            record = output["controlled_record"]
            self.assertEqual(record["local_supporting_evidence"]["status"], "METADATA_AND_LOCAL_COMPOSITION_CHECKED")
            self.assertEqual(record["customer_acceptance"], "OPEN")
            self.assertEqual(set(output["contractual_quality_inputs"]), set(QUALITY_INPUTS))
            self.assertEqual({value["state"] for value in output["contractual_quality_inputs"].values()}, {"INPUT_OPEN"})
            self.assertEqual(output["confidentiality"], "PUBLIC_SYNTHETIC_ONLY")

    def test_wrong_customer_scope_refused(self):
        with self.assertRaisesRegex(ValueError, "wrong customer"):
            package("source", self.sink, self.composition, self.license, self.links)

    def test_unknown_verification_link_refused(self):
        altered = self.canonical.replace(b'"T-SUP-018"', b'"T-SUP-XXX"')
        with self.assertRaisesRegex(ValueError, "identities drifted"):
            requirement_links(altered)


if __name__ == "__main__":
    unittest.main()
