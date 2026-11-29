# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from swe2_link_inventory import parse_nm, queue_record, profile_inventory


class LinkTests(unittest.TestCase):
    def test_static_storage_separate_from_object(self):
        syms = parse_nm("0010 0048 B commands\n0058 0060 b _k_fifo_buf_commands\n")
        result = queue_record(syms, "commands", 2)
        self.assertEqual(result["objects"][0]["bytes"], 72)
        self.assertEqual(result["storage"]["storage_bytes"], 96)
        self.assertEqual(result["storage"]["derived_bytes_per_slot"], 48)
        self.assertEqual(result["high_water"], "NOT_MEASURED")

    def test_missing_or_ambiguous_storage(self):
        for raw in ("0000 0048 B commands",
                    "0000 0061 b _k_fifo_buf_commands",
                    "0000 0060 b _k_fifo_buf_commands\n0100 0060 b _k_fifo_buf_commands.0"):
            self.assertIsNone(queue_record(parse_nm(raw), "commands", 2)["storage"])

    def test_exact_ipc_representatives(self):
        syms = parse_nm("0010 0020 T zarc_profile_ipc_open\n")
        self.assertEqual(profile_inventory("companion", syms)["ipc_symbol_review"], "REVIEW_MISMATCH")
        self.assertEqual(profile_inventory("integrated", syms)["ipc_symbol_review"], "SELECTED_SYMBOLS_PRESENT")
        self.assertEqual(profile_inventory("edge", {})["ipc_symbol_review"], "NO_SELECTED_IPC_SYMBOLS")

    def test_native_contexts_not_promoted(self):
        syms = parse_nm("0010 0800 b worker_stack\n1000 0400 b sys_work_q_stack\n")
        result = profile_inventory("companion", syms)
        self.assertEqual(len(result["native_context_symbol_candidates"]), 2)
        self.assertEqual(result["runtime_contexts"], "UNRESOLVED_NOT_A_RUNTIME_THREAD_INVENTORY")


if __name__ == "__main__":
    unittest.main()
