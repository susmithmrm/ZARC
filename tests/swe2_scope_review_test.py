# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from architecture_selection import blockers, evaluate, load
from swe2_scope_review import review


class ScopeTests(unittest.TestCase):
    def setUp(self):
        self.model, self.requirements, _, _ = load()
        self.rules = {r["expression"]: r for r in self.model["rules"]}

    def scenario(self, facts):
        return {key: evaluate(rule, facts) for key, rule in self.rules.items()}

    def test_profile_scenarios(self):
        # Synthetic truth tables, not approved product configurations.
        cases = [
            ("standalone", {"profile.C": False, "profile.I": False, "profile.Z": False,
                            "topology.zonal": False, "capability.LEGACY": False},
             {"C:UART": False, "I": False, "Z": False, "SELECTED:ZONE": False,
              "SELECTED:LEGACY": False}),
            ("legacy_distributed", {"profile.C": False, "profile.I": False, "profile.Z": False,
                                    "capability.LEGACY": True},
             {"SELECTED:LEGACY": True, "C:UART": False}),
            ("companion", {"profile.C": True, "resolved_bindings.uart_admitted": True,
                           "approved_reference_scope.physical_bench": False},
             {"C:UART": True, "G1-C-LAB": False}),
            ("zonal", {"profile.Z": True}, {"Z": True, "SELECTED:ZONE": True}),
            ("zonal_topology", {"profile.Z": False, "topology.zonal": True},
             {"Z": False, "SELECTED:ZONE": True}),
            ("integrated", {"profile.I": True, "resolved_bindings.ipc_selected": True},
             {"I": True, "I:IPC": True}),
            ("ai_disabled", {"capability.EDGE_AI": False, "capability.EXTERNAL_AI": False},
             {"SELECTED:EDGE_AI": False, "SELECTED:EDGE_AI_OR_EXTERNAL_AI": False}),
            ("ai_local", {"capability.EDGE_AI": True, "capability.EXTERNAL_AI": False},
             {"SELECTED:EDGE_AI": True, "SELECTED:EDGE_AI_OR_EXTERNAL_AI": True}),
            ("ai_external", {"capability.EDGE_AI": False, "capability.EXTERNAL_AI": True},
             {"SELECTED:EDGE_AI": False, "SELECTED:EDGE_AI_OR_EXTERNAL_AI": True}),
        ]
        for name, facts, expected in cases:
            with self.subTest(scenario=name):
                actual = self.scenario(facts)
                for key, value in expected.items():
                    self.assertIs(actual[key], value)
                self.assertIsNone(actual["ALL"])

    def test_unresolved_prerequisites(self):
        facts = {"capability.BROKER": True, "capability.HOST": False}
        self.assertIn(("SELECTED:BROKER", "SELECTED:HOST"), blockers(self.rules, facts))
        self.assertIn(("SELECTED:BROKER", "SELECTED:TRANSPORT"), blockers(self.rules, facts))
        self.assertIn(("SELECTED:AI_SAFETY", "SELECTED:EDGE_AI_OR_EXTERNAL_AI"),
                      blockers(self.rules, {"capability.AI_SAFETY": True}))
        self.assertIn(("SELECTED:TSN", "SELECTED:TIME_SYNC"),
                      blockers(self.rules, {"capability.TSN": True, "capability.ETHERNET": True,
                                             "approved_tsn.schedule_requires_time_sync": True}))
        self.assertIn(("SELECTED:SERVICE", "SELECTED:SOFTWARE_INVENTORY"),
                      blockers(self.rules, {"capability.SERVICE": True}))

    def test_conservative_fact_review(self):
        result = review()
        self.assertEqual(len(result["requirements"]), len(self.requirements))
        self.assertEqual(len(result["expression_results"]), len(self.rules))
        self.assertIsNone(result["expression_results"]["SELECTED:VERIFIED_BOOT"])
        self.assertIsNone(result["expression_results"]["SELECTED:SERIALIZATION"])
        self.assertEqual({r["requirement"] for r in result["requirements"]
                          if r["disposition"] == "PORTFOLIO_RETAINED"},
                         set(self.model["portfolio_nonwaivable"]))
        self.assertTrue(all(r["applicability_approval"] == "OPEN" and
                            r["acceptance"] == "NOT RUN" and r["accountable_owner_role"]
                            for r in result["requirements"]))


if __name__ == "__main__":
    unittest.main()
