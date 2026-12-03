# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import json
from pathlib import Path
import tempfile
import unittest
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from build_provenance_manifest import BOARDS, canonical, digest
from physical_portability_intake import LABELS, assess, measurement, template


class Intake(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.sha = "a" * 40
        self.provenance = self.root / "provenance.json"
        self.native = self.root / "native"
        self.native.mkdir()
        self.operator = self.root / "bench"
        variants = []
        for i, board in enumerate(BOARDS):
            image = str(i + 1) * 64
            body = {"board": board, "build_scope": "BUILD_ONLY", "source": {"commit": self.sha},
                    "image": {"kind": "ELF_BUILD_OUTPUT", "sha256": image},
                    "evidence_sha256": {"zephyr.elf": image}, "physical_execution": "NOT RUN",
                    "qualification_asserted": False}
            variants.append({"manifest_sha256": digest(canonical(body)), "manifest": body})
        self.save(self.provenance, {"schema": 1, "source_commit": self.sha, "scope": "BUILD_ONLY",
                                   "variants": variants, "physical_execution": "NOT RUN", "release_admission": "OPEN"})
        self.save(self.native / "comparison.json", {"source_commit": self.sha,
                  "comparison": "exact logical frame match", "qualification_asserted": False})
        self.raw = self.fixture()
        (self.native / "native-stdout.txt").write_text(self.raw)
        self.templates = template(self.provenance)["operator_report_templates"]

    @staticmethod
    def save(path, data):
        path.write_text(json.dumps(data))

    @staticmethod
    def fixture():
        # Synthetic local test data only. This string is never distributed as bench evidence.
        lines = []
        for s, case in enumerate(("nominal", "stale", "invalid", "duplicate")):
            for i, t in enumerate((20000, 35000, 45000, 35000, 25000)):
                fault = (0, 7, 3, 8)[s] if i >= 3 else 0
                row = dict(generation=i, now_ms=i*10, sequence=2 if s == 3 and i == 3 else i,
                           measured_ms=9 if s == 1 and i == 3 else i*10, temperature_mc=t,
                           input_quality=0 if s == 2 and i == 3 else 1,
                           simulated_demand_permille=1000 if fault or i in (2, 3) else 0, fault=fault)
                lines.append(f"ZARC_FRAME {case} " + json.dumps(row))
        return "\n".join(lines + ["ZARC_REPLAY_COMPLETE", ""])

    def submitted(self, board, **changes):
        root = self.operator / board
        root.mkdir(parents=True, exist_ok=True)
        record = dict(self.templates[board])
        image = record["expected_elf_sha256"]
        record.update(dict.fromkeys(LABELS, "TEST_ONLY"))
        record.update(operator_alias="TEST_INJECTED_OPERATOR", observer_alias="TEST_INJECTED_OBSERVER",
                      bench_status="CAPTURES RETURNED", standalone_bench_only=True,
                      started_utc="2026-01-02T03:04:05Z", programmed_input_sha256=image,
                      port_effort_minutes=4, timing_limit_us=20, timing_limit_ref="TEST_ONLY_LIMIT",
                      timing_uncertainty_us=2)
        samples = {"uart.txt": self.raw, "programmer.txt": f"ZARC_FLASH_INPUT_SHA256 {image}\nTEST_ONLY\n",
                   "instrument.csv": "sample_index,step_us\n0,7\n1,9\n", "effort.txt": "TEST_ONLY\n"}
        for name, value in samples.items():
            (root / name).write_text(value)
        record["raw_sha256"] = {name: digest(value.encode()) for name, value in samples.items()}
        record.update(changes)
        self.save(root / "report.json", record)
        return root

    def test_not_run_and_missing_never_report_success(self):
        first = self.operator / BOARDS[0]
        first.mkdir(parents=True)
        self.save(first / "report.json", self.templates[BOARDS[0]])
        result = assess(self.provenance, self.native, self.operator)
        self.assertEqual(result["boards"][0]["discrepancies"], ["BENCH_NOT_RUN"])
        self.assertEqual(result["boards"][1]["discrepancies"], ["REPORT_MISSING_OR_INVALID"])
        self.assertEqual(result["intake"], "DISCREPANCIES")

    def test_returned_captures_still_require_independent_review(self):
        for board in BOARDS:
            self.submitted(board)
        result = assess(self.provenance, self.native, self.operator)
        self.assertEqual(result["intake"], "REVIEW_REQUIRED")
        self.assertEqual(result["independent_review"], "OPEN")
        self.assertFalse(result["qualification_asserted"])
        self.assertEqual(result["physical_execution"], "OPERATOR_REPORTS_ONLY")
        self.assertEqual({row["logical_frames"] for row in result["boards"]}, {"MATCHED_ORACLE_AND_NATIVE"})

    def test_timing_tampering_and_wrong_image(self):
        first = self.submitted(BOARDS[0], timing_limit_us=10)
        self.submitted(BOARDS[1], programmed_input_sha256="b" * 64)
        (first / "uart.txt").write_text("wrong")
        result = assess(self.provenance, self.native, self.operator)
        self.assertIn("DECLARED_TIMING_LIMIT_EXCEEDED", result["boards"][0]["discrepancies"])
        self.assertIn("MISSING_OR_INVALID_RAW:uart.txt", result["boards"][0]["discrepancies"])
        self.assertIn("different image", result["boards"][1]["detail"])

    def test_abort_mismatch_and_measurement_schema(self):
        self.submitted(BOARDS[0], bench_status="ABORTED")
        result = assess(self.provenance, self.native, self.operator)
        self.assertEqual(result["boards"][0]["discrepancies"], ["BENCH_ABORTED_REVIEW_RAW_CAPTURE"])
        with self.assertRaisesRegex(ValueError, "sample order"):
            measurement("sample_index,step_us\n1,7\n")
        self.save(self.native / "comparison.json", {"source_commit": "b" * 40,
                  "comparison": "exact logical frame match", "qualification_asserted": False})
        with self.assertRaisesRegex(ValueError, "exact build revision"):
            assess(self.provenance, self.native, self.operator)


if __name__ == "__main__":
    unittest.main()
