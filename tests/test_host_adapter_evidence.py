# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Validate actual completed adapter evidence; derived refusal fixtures are not new observations."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from host_adapter_comparison import parse_sse

EVIDENCE = Path(sys.argv.pop(1))


class AdapterEvidence(unittest.TestCase):
    def setUp(self):
        self.summary = json.loads((EVIDENCE / "comparison.json").read_text())
        self.raw = (EVIDENCE / "nominal" / "live-stdout.sse").read_bytes()
        self.revision = self.summary["source_commit"]
        self.digest = self.summary["artifact_sha256"]

    def test_exact_executions_and_distinct_cursors(self):
        self.assertEqual(self.summary["semantic_match"], "EXACT_LOGICAL_FRAMES")
        self.assertEqual(self.summary["verified_live_methods"], {"GET": 200, "POST": 405})
        self.assertFalse(self.summary["qualification_asserted"])
        ids = {case["live_execution_id"] for case in self.summary["scenarios"]}
        self.assertEqual(len(ids), 4)
        self.assertEqual(sum(case["frames"] for case in self.summary["scenarios"]), 20)
        frames, execution = parse_sse(self.raw, "nominal", self.revision, self.digest)
        self.assertEqual(frames, json.loads((EVIDENCE / "nominal" / "matched-frames.json").read_text()))
        self.assertIn(execution, ids)

    def test_reject_incomplete_or_wrong_artifact(self):
        with self.assertRaisesRegex(ValueError, "identity"):
            parse_sse(self.raw, "nominal", self.revision, "0" * 64)
        partial = self.raw.removesuffix(b"\n\n")
        with self.assertRaisesRegex(ValueError, "partial"):
            parse_sse(partial, "nominal", self.revision, self.digest)


if __name__ == "__main__":
    unittest.main()
