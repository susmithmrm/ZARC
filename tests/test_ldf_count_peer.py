# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from ldf_count_peer import decode_count, run

FIXTURE = ROOT / "lab/ldf-migration/bench-counter.ldf"


class BenchCount(unittest.TestCase):
    def test_upstream_parser_and_all_values(self):
        report = run(FIXTURE.read_bytes())
        self.assertEqual(report["raw_vectors_checked"], 256)
        self.assertEqual(report["selected_vectors"][-1], {"payload_hex": "ff", "typed_count": 255})
        self.assertEqual(report["live_lin_bus"], "NOT RUN")
        self.assertEqual(report["migration_acceptance"], "OPEN")

    def test_refuse_mutated_scope_and_non_exact_payload(self):
        with self.assertRaisesRegex(ValueError, "altered"):
            run(FIXTURE.read_bytes().replace(b"0x12", b"0x13", 1))
        for bad in (b"", b"\x00\x00", bytearray((0,))):
            with self.assertRaisesRegex(ValueError, "one byte"):
                decode_count(bad)


if __name__ == "__main__":
    unittest.main()
