# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from host_evidence_continuity import classify


class ContinuityTests(unittest.TestCase):
    def test_scoped_change_supersedes_unknown_and_matching_frames(self):
        state, affected, unknown = classify(
            {"include/zarc/control.h", "new/unknown.c", "docs/note.md"}, True, True)
        self.assertEqual((state, affected, unknown),
                         ("INVALIDATED", ["include/zarc/control.h"], ["new/unknown.c"]))

    def test_only_declared_documentation_scope_is_inert(self):
        self.assertEqual(classify({"docs/note.md"}, True, True)[0], "PRESERVED_FOR_REVIEW")
        self.assertEqual(classify({"docs-neighbor/unknown.md"}, True, True)[0], "UNKNOWN_IMPACT")

    def test_tool_variation_and_divergent_observations(self):
        self.assertEqual(classify(set(), False, True)[0], "UNKNOWN_IMPACT")
        self.assertEqual(classify(set(), True, False)[0], "INVALIDATED")


if __name__ == "__main__":
    unittest.main()
