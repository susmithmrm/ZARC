import json
import socket
import tempfile
import unittest
from pathlib import Path

from engineering.local_exchange.input_inspection import compare_to_oracle, inspect_workspace
from engineering.local_exchange.model import compare_snapshots, take_snapshot
from engineering.local_exchange.offline import NetworkBlockedError, network_blocked
from tests.local_exchange.helpers import EXPECTED, WORKSPACE, force_rmtree


class OfflineGuardTests(unittest.TestCase):
    def test_network_is_blocked_and_counted(self):
        with network_blocked() as record:
            with self.assertRaises(NetworkBlockedError):
                socket.socket()
        self.assertEqual(record["network_attempts"], 1)


class InspectionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="zarc-h0-inspect-"))

    def tearDown(self):
        force_rmtree(self.tmp)

    def test_inspection_matches_independent_oracle(self):
        result = inspect_workspace(WORKSPACE, EXPECTED, offline=True)
        self.assertEqual(result["verdict"], "PASS", result.get("oracle_differences"))
        self.assertTrue(result["oracle_match"])
        self.assertTrue(result["source_unchanged"])
        self.assertEqual(result["network_attempts"], 0)
        self.assertEqual(result["validation"]["verdict"], "PASS")
        self.assertIn("zarc.inventory/1.0.0", {item["schema_id"] for item in result["schema_registry"]})

    def test_inspection_does_not_write_to_workspace(self):
        before = take_snapshot(WORKSPACE)
        inspect_workspace(WORKSPACE, EXPECTED, offline=True)
        after = take_snapshot(WORKSPACE)
        self.assertEqual(compare_snapshots(before, after), [])

    def test_oracle_difference_is_reported(self):
        oracle = json.loads(EXPECTED.read_text(encoding="utf-8"))
        oracle["revisions"]["rev-2"][0]["value"] = "tampered"
        tampered = self.tmp / "oracle.json"
        tampered.write_text(json.dumps(oracle), encoding="utf-8")
        result = inspect_workspace(WORKSPACE, tampered, offline=True)
        self.assertEqual(result["verdict"], "FAIL")
        self.assertFalse(result["oracle_match"])
        self.assertTrue(result["oracle_differences"])

    def test_compare_rejects_reordered_input(self):
        oracle = json.loads(EXPECTED.read_text(encoding="utf-8"))
        actual = {
            "workspace_id": oracle["workspace_id"],
            "configuration_id": oracle["configuration_id"],
            "active_revision": oracle["active_revision"],
            "files": list(reversed(oracle["files"])),
            "revisions": {
                key: list(reversed(value)) for key, value in oracle["revisions"].items()
            },
        }
        self.assertEqual(compare_to_oracle(actual, oracle), [])


if __name__ == "__main__":
    unittest.main()
