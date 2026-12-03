# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from graphml_dependency_review import compatibility, lock_identity


class DependencyTests(unittest.TestCase):
    def test_exact_hash_is_required(self):
        value = "a" * 64
        self.assertEqual(lock_identity(f"# scope\nnetworkx==3.4.2 --hash=sha256:{value}\n".encode()),
                         ("3.4.2", value))
        for incomplete in ("networkx>=3.4.2", "networkx==3.4.2", "other==3.4.2"):
            with self.subTest(line=incomplete), self.assertRaises(ValueError):
                lock_identity(incomplete.encode())

    def test_cannot_infer_compatibility_from_stale_or_incomplete_report(self):
        record = {"source_commit": "new", "implementation": "NetworkX", "implementation_version": "3.4.2",
                  "statuses_preserved": True, "approval_inferred": False, "nodes": 10, "links": 9}
        self.assertEqual(compatibility(record, "new", "3.4.2"), "OBSERVED_SCOPED_ROUNDTRIP")
        for changed in ({"source_commit": "prior"}, {"implementation_version": "3.5"},
                        {"statuses_preserved": "true"}, {"nodes": 0}):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                compatibility({**record, **changed}, "new", "3.4.2")


if __name__ == "__main__":
    unittest.main()
