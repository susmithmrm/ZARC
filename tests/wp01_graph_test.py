# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import copy
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from target_manifest import reconcile_kconfig
from wp01_graph import canonical, graph, load_json, verify_projection


def manifest(profile="companion"):
    return load_json(ROOT / f"config/targets/native-sim-{profile}.json")


class GraphTests(unittest.TestCase):
    def test_four_candidate_profiles(self):
        for profile in ("companion", "edge", "zonal", "integrated"):
            with self.subTest(profile=profile):
                m = manifest(profile)
                g = graph(m)
                self.assertEqual(g["status"], "CANDIDATE_GRAPH_NOT_ADMITTED")
                self.assertEqual(len(g["services"]), len(m["services"]))
                self.assertEqual(len(g["resources"]), len(m["resources"]))
                self.assertEqual(g["native"]["status"], "UNRESOLVED")
                self.assertEqual(g["identity_stages"]["observed"], "UNRESOLVED")
                self.assertEqual(canonical(g), canonical(graph(m)))
                verify_projection(g, m)

    def test_graph_conflicts(self):
        m = manifest()
        for mutation in (
            lambda x: x["services"][0]["dependencies"].append(4),
            lambda x: x["services"][1]["dependencies"].append(999),
            lambda x: x["services"][1].update(id=1),
            lambda x: x["resources"].append(copy.deepcopy(x["resources"][0])),
            lambda x: x["resources"][0]["owners"].update(run="unallocated"),
            lambda x: x["features"].update(unknown=True),
            lambda x: x["features"].update(pm=1),
            lambda x: x["budgets"].update(ram_bytes=10240),
        ):
            bad = copy.deepcopy(m)
            mutation(bad)
            with self.assertRaises(ValueError):
                graph(bad)

    def test_projection_tamper(self):
        m = manifest()
        g = graph(m)
        g["startup_edges"][0]["prerequisite"] = "service:999"
        with self.assertRaisesRegex(ValueError, "diverges"):
            verify_projection(g, m)
        g = graph(m)
        g["resources"][0]["phase_owners"]["run"] = "broker"
        with self.assertRaises(ValueError):
            verify_projection(g, manifest())

    def test_native_conflicts(self):
        with tempfile.TemporaryDirectory() as temp:
            cfg = Path(temp) / ".config"
            fixture = ('CONFIG_ZARC_REFERENCE_PROFILE="companion"\n'
                       'CONFIG_NVS=y\nCONFIG_PM_DEVICE_RUNTIME=y\nCONFIG_ZBUS=y\n')
            cfg.write_text(fixture)
            g = graph(manifest(), cfg)
            self.assertEqual(g["native"]["status"], "SUPPLIED_KCONFIG_FEATURES_MATCH_NOT_ADMITTED")
            self.assertEqual(g["native"]["build_identity"], "UNRESOLVED")
            for changed in (fixture.replace('"companion"', '"edge"'),
                            fixture + "CONFIG_CAN=y\n",
                            fixture + "CONFIG_ZBUS=n\n"):
                cfg.write_text(changed)
                with self.assertRaises(ValueError):
                    graph(manifest(), cfg)

    def test_kconfig_reconciliation_uses_the_hashed_snapshot(self):
        with tempfile.TemporaryDirectory() as temp:
            cfg = Path(temp) / ".config"
            fixture = ('CONFIG_ZARC_REFERENCE_PROFILE="companion"\n'
                       'CONFIG_NVS=y\nCONFIG_PM_DEVICE_RUNTIME=y\nCONFIG_ZBUS=y\n')
            cfg.write_text(fixture)
            snapshot = cfg.read_bytes()

            def replace_before_reconcile(candidate, source):
                cfg.write_text(fixture + "CONFIG_ZBUS=n\n")
                return reconcile_kconfig(candidate, source)

            with mock.patch("wp01_graph.reconcile_kconfig", side_effect=replace_before_reconcile):
                result = graph(manifest(), cfg)
            self.assertEqual(result["native"]["status"],
                             "SUPPLIED_KCONFIG_FEATURES_MATCH_NOT_ADMITTED")
            self.assertEqual(result["native"]["kconfig_sha256"],
                             hashlib.sha256(snapshot).hexdigest())

    def test_projection_is_detached_from_input(self):
        m = manifest()
        snapshot = copy.deepcopy(m)
        g = graph(m)
        g["resources"][0]["phase_owners"]["run"] = "broker"
        g["declared_tasks"][0]["priority"] = 99
        g["declared_budgets"]["ram_bytes"] = 1
        self.assertEqual(m, snapshot)
        with self.assertRaises(ValueError):
            graph([])

    def test_duplicate_json(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "duplicate.json"
            path.write_text('{"features": {}, "features": {}}')
            with self.assertRaisesRegex(ValueError, "duplicate JSON"):
                load_json(path)


    def test_nonfinite_json(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "nonfinite.json"
            for token in ("NaN", "Infinity", "-Infinity", "1e999"):
                path.write_text('{"value":' + token + '}')
                with self.subTest(token=token), self.assertRaisesRegex(
                        ValueError, "nonfinite JSON number"):
                    load_json(path)

    def test_cli_rejects_duplicate_and_nonfinite_json(self):
        valid = json.dumps(manifest())
        duplicate = valid.replace('"maturity": "CANDIDATE"',
                                  '"maturity": "SUPPORTED", "maturity": "CANDIDATE"', 1)
        cases = (("duplicate", duplicate, "duplicate JSON field: maturity"),
                 ("nonfinite", valid[:-1] + ',"extension_note":NaN}',
                  "nonfinite JSON number: NaN"))
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "candidate.json"
            output = root / "graph.json"
            for label, text, message in cases:
                source.write_text(text)
                with self.subTest(label=label):
                    result = subprocess.run(
                        [sys.executable, str(ROOT / "tools/wp01_graph.py"),
                         str(source), "--out", str(output)],
                        capture_output=True, text=True, check=False)
                    self.assertEqual(result.returncode, 1)
                    self.assertIn(message, result.stderr)
                    self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
