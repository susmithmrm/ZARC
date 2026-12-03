# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from investigation_comparison import ALLOWED, GUIDE, PACKAGER, PAIRS, PURPOSE, compare, confirm_replay
from reference_lab import run


class ComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stale = run(BINARY, "stale")
        cls.nominal = run(BINARY, "nominal")

    def test_paired_retained_trace_and_exact_reproduction(self):
        full = compare(self.stale, PURPOSE, sorted(ALLOWED))
        self.assertEqual(full["withheld_fields"], [])
        self.assertEqual(full["observations"], 5)
        self.assertEqual(full["binary_sha256"], self.stale["binary_sha256"])
        self.assertNotIn("frames", full)
        self.assertEqual(confirm_replay(self.stale, full, BINARY),
                         {"status": "EXACT_LOCAL_REPLAY", "scenario": "stale"})
        for key in (GUIDE, PACKAGER):
            path = full["comparison"][key]
            self.assertEqual(path["scenario"], "stale")
            self.assertEqual(path["missing_fields"], [])
            self.assertEqual(len(path["elapsed_ns"]), PAIRS)
            self.assertTrue(all(type(v) is int and v >= 0 for v in path["elapsed_ns"]))
        nominal = compare(self.nominal, PURPOSE, sorted(ALLOWED))
        self.assertIsNone(nominal["comparison"][GUIDE]["scenario"])
        self.assertEqual(nominal["comparison"][PACKAGER]["scenario"], "nominal")

    def test_withheld_field_is_visible_and_cannot_trigger_replay(self):
        full = compare(self.stale, PURPOSE, sorted(ALLOWED))
        reduced = compare(self.stale, PURPOSE, sorted(ALLOWED - {"measured_ms"}))
        self.assertNotEqual(full["approved_projection_sha256"], reduced["approved_projection_sha256"])
        self.assertEqual(reduced["withheld_fields"], ["measured_ms"])
        for key in (GUIDE, PACKAGER):
            self.assertIsNone(reduced["comparison"][key]["scenario"])
            self.assertIn("measured_ms", reduced["comparison"][key]["missing_fields"])
        self.assertEqual(confirm_replay(self.stale, reduced, Path("must-not-run")),
                         {"status": "UNRESOLVED"})

    def test_no_unapproved_projection(self):
        for purpose, fields in (("other", ["fault"]), (PURPOSE, []),
                                (PURPOSE, ["raw-device"]), (PURPOSE, ["fault", "fault"])):
            with self.assertRaises(ValueError):
                compare(self.stale, purpose, fields)


if __name__ == "__main__":
    BINARY = Path(sys.argv.pop(1))
    unittest.main()
