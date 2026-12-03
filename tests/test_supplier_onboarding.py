# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
FIXTURE = ROOT / "lab" / "supplier-onboarding"
sys.path.insert(0, str(TOOLS))

from scoped_evidence import canonical, sha
from supplier_onboarding import check


class SupplierOnboardingTest(unittest.TestCase):
    def setUp(self):
        self.composition = json.loads((FIXTURE / "composition.json").read_text())
        self.packet = json.loads((FIXTURE / "sink-packet.json").read_text())
        self.notice = (ROOT / "LICENSE").read_bytes()

    def test_consumes_two_supplier_packets_through_cli(self):
        for file, owner in (("source-packet.json", "supplier-source"), ("sink-packet.json", "supplier-sink")):
            with self.subTest(file=file):
                run = subprocess.run(
                    [sys.executable, TOOLS / "supplier_onboarding.py", FIXTURE / file,
                     FIXTURE / "composition.json", ROOT / "LICENSE"],
                    capture_output=True, check=True, text=True,
                )
                report = json.loads(run.stdout)
                self.assertEqual(report["status"], "METADATA_AND_LOCAL_COMPOSITION_CHECKED")
                self.assertEqual(report["declared_owner"], owner)
                self.assertEqual(report["independent_review"], "OPEN")
                self.assertFalse(report["authorization_asserted"])
                self.assertEqual(report["packet_sha256"], sha(canonical(json.loads((FIXTURE / file).read_text()))))

    def test_missing_owner_and_unexpected_private_input_refused(self):
        for field in ("owner", "interface", "limitations"):
            incomplete = dict(self.packet)
            del incomplete[field]
            with self.assertRaisesRegex(ValueError, "packet schema"):
                check(incomplete, self.composition, self.notice)
        with self.assertRaisesRegex(ValueError, "packet schema"):
            check(dict(self.packet, private_payload="not accepted"), self.composition, self.notice)

    def test_exact_interfaces_and_dependencies_checked(self):
        changed = copy.deepcopy(self.packet)
        changed["interface"][0]["version"] = "2.0.0"
        with self.assertRaisesRegex(ValueError, "interface declarations differ"):
            check(changed, self.composition, self.notice)
        changed = copy.deepcopy(self.packet)
        changed["dependencies"][0]["version"] = "3.0.0"
        with self.assertRaisesRegex(ValueError, "dependency declarations differ"):
            check(changed, self.composition, self.notice)

    def test_matching_hash_alone_does_not_accept_incompatible_plan(self):
        changed = copy.deepcopy(self.composition)
        changed["bindings"] = []
        packet = dict(self.packet, composition_sha256=sha(canonical(changed)))
        with self.assertRaisesRegex(ValueError, "required input unbound"):
            check(packet, changed, self.notice)

    def test_catalog_only_component_is_not_a_tested_exchange(self):
        changed = copy.deepcopy(self.composition)
        changed["bindings"] = []
        changed["instances"].pop()
        packet = dict(self.packet, composition_sha256=sha(canonical(changed)))
        with self.assertRaisesRegex(ValueError, "not instantiated"):
            check(packet, changed, self.notice)

    def test_changed_notice_and_composition_refused(self):
        with self.assertRaisesRegex(ValueError, "notice identity"):
            check(self.packet, self.composition, self.notice + b"\n")
        changed = copy.deepcopy(self.composition)
        changed["node"]["id"] = "other-node"
        with self.assertRaisesRegex(ValueError, "composition identity"):
            check(self.packet, changed, self.notice)


if __name__ == "__main__":
    unittest.main()
