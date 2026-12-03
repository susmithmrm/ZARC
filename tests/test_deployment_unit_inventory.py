# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import copy
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from deployment_unit_inventory import policies, read


class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.fixture = read(ROOT / "tests/fixtures/host-deployment-policy.json")

    def test_selected_owner_and_roles(self):
        data = policies(self.fixture)
        self.assertEqual(data["zarc_record"]["kind"], "WHOLE_HOST_EXECUTABLE")
        self.assertEqual(data["zarc"]["included_in"], "zarc_record")

    def test_missing_owner_and_required_policies_are_refused(self):
        for key in ("owner_role", "replacement", "activation", "recovery"):
            with self.subTest(key=key):
                data = copy.deepcopy(self.fixture)
                del data["units"]["zarc_record"][key]
                with self.assertRaisesRegex(ValueError, "missing owner or lifecycle"):
                    policies(data)
        self.fixture["units"]["zarc_record"]["owner_role"] = " "
        with self.assertRaisesRegex(ValueError, "missing owner"):
            policies(self.fixture)

    def test_archive_cannot_be_promoted_or_omitted(self):
        data = copy.deepcopy(self.fixture)
        data["units"]["zarc"]["kind"] = "INDEPENDENT_LOADABLE_MODULE"
        with self.assertRaisesRegex(ValueError, "independent deployment"):
            policies(data)
        del self.fixture["units"]["zarc"]
        with self.assertRaisesRegex(ValueError, "ownership coverage"):
            policies(self.fixture)


if __name__ == "__main__":
    unittest.main()
