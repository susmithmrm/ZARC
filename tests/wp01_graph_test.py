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
from wp01_graph import canonical, graph, load_json, verify_projection, validate_zone_topology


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



    def topology_fixture(self):
        return {
            "schema": 1, "status": "CANDIDATE_NOT_ADMITTED", "board": "native_sim/native/64",
            "controllers": [{"id": "zone_a", "sleep_states": ["RUN", "IDLE"]},
                            {"id": "zone_b", "sleep_states": ["RUN"]}],
            "domains": [{"id": "power_a", "owner": "zone_a", "requires": [],
                         "feedback_policy": "VALID_REQUIRED", "unavailable_policy": "UNAVAILABLE_NO_EFFECT"},
                        {"id": "power_b", "owner": "zone_b", "requires": ["power_a"],
                         "feedback_policy": "VALID_REQUIRED", "unavailable_policy": "UNAVAILABLE_NO_EFFECT"}],
            "endpoints": [{"id": "indicator", "owner": "zone_a", "domain": "power_a",
                           "resource": "virtual_a", "kind": "OBSERVATION"},
                          {"id": "wake", "owner": "zone_a", "domain": "power_a",
                           "resource": "virtual_wake", "kind": "WAKE_OBSERVATION"},
                          {"id": "sample", "owner": "zone_b", "domain": "power_b",
                           "resource": "virtual_b", "kind": "OBSERVATION"}],
            "mandatory_endpoints": ["indicator", "sample"],
            "routes": [{"endpoint": "sample", "source": "zone_b", "consumer": "zone_a",
                        "policy": "READ_ONLY"}],
            "wake_sources": [{"endpoint": "wake", "owner": "zone_a", "states": ["IDLE"],
                              "quality_policy": "VALID_REQUIRED_UNKNOWN_UNAVAILABLE"}],
        }

    def test_topology_orders_power_dependencies_without_admission(self):
        fixture = self.topology_fixture()
        report = validate_zone_topology(fixture)
        self.assertEqual(report["power_start_order"], ["power_a", "power_b"])
        self.assertEqual(report["endpoints"], 3)
        self.assertEqual(report["wake_sources"], 1)
        self.assertFalse(report["approval_asserted"])
        self.assertFalse(report["physical_validation_asserted"])
        self.assertEqual(report["topology_sha256"], hashlib.sha256(canonical(fixture)).hexdigest())

    def test_topology_rejects_contradictory_allocations(self):
        for mutate in (
            lambda p: p.update(status="ADMITTED"),
            lambda p: p["controllers"].append(copy.deepcopy(p["controllers"][0])),
            lambda p: p["endpoints"][2].update(resource="virtual_a"),
            lambda p: p["endpoints"][2].update(owner="zone_a"),
            lambda p: p["mandatory_endpoints"].append("missing"),
            lambda p: p["routes"][0].update(source="zone_a"),
            lambda p: p["routes"][0].update(policy="CONTROL"),
            lambda p: p["routes"].append(copy.deepcopy(p["routes"][0])),
            lambda p: p["domains"][0]["requires"].append("power_b"),
            lambda p: p["domains"][0]["requires"].append("missing"),
            lambda p: p["domains"][0].update(feedback_policy="ASSUME_VALID"),
            lambda p: p["domains"][0].update(unavailable_policy="ASSUME_ON"),
            lambda p: p["wake_sources"].clear(),
            lambda p: p["wake_sources"][0].update(owner="zone_b"),
            lambda p: p["wake_sources"][0].update(states=["RUN"]),
            lambda p: p["wake_sources"][0].update(quality_policy="ASSUME_VALID"),
            lambda p: p["controllers"][1]["sleep_states"].append("IDLE"),
            lambda p: p["controllers"][0]["sleep_states"].append("SUSPENDED"),
        ):
            fixture = self.topology_fixture()
            mutate(fixture)
            with self.subTest(fixture=fixture), self.assertRaises(ValueError):
                validate_zone_topology(fixture)

if __name__ == "__main__":
    unittest.main()
