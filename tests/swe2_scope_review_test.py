# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
from contextlib import redirect_stderr
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import architecture_selection
from architecture_selection import blockers, evaluate, load
from swe2_scope_review import main as scope_main, review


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

    def test_cli_rejects_duplicate_and_nonfinite_json_without_replacing_output(self):
        cases = (
            ('{"baseline":"first","baseline":"second"}', "duplicate JSON field"),
            ('{"baseline":"architecture-v1.0.0","value":1e999}', "nonfinite JSON number"),
        )
        for raw, message in cases:
            with self.subTest(message=message), tempfile.TemporaryDirectory() as d:
                work = Path(d)
                real = work / "realization"
                real.mkdir()
                (real / "selection-model.json").write_text(raw, encoding="utf-8")
                output = work / "review.json"
                output.write_bytes(b"previous")
                argv = ["swe2_scope_review.py", "--out", str(output)]
                errors = io.StringIO()
                with mock.patch.object(architecture_selection, "REAL", real), \
                        mock.patch.object(sys, "argv", argv), redirect_stderr(errors), \
                        self.assertRaises(SystemExit) as failure:
                    scope_main()
                self.assertEqual(failure.exception.code, 1)
                self.assertIn(message, errors.getvalue())
                self.assertEqual(output.read_bytes(), b"previous")

    def test_atomic_output_failure_preserves_previous_review(self):
        with tempfile.TemporaryDirectory() as d:
            output = Path(d) / "review.json"
            output.write_bytes(b"previous")
            argv = ["swe2_scope_review.py", "--out", str(output)]
            errors = io.StringIO()
            with mock.patch.object(sys, "argv", argv), \
                    mock.patch("evidence_io.os.replace", side_effect=OSError("replace failed")), \
                    redirect_stderr(errors), self.assertRaises(SystemExit) as failure:
                scope_main()
            self.assertEqual(failure.exception.code, 1)
            self.assertIn("replace failed", errors.getvalue())
            self.assertEqual(output.read_bytes(), b"previous")
            self.assertEqual(list(Path(d).glob("review.json.*.tmp")), [])


if __name__ == "__main__":
    unittest.main()
