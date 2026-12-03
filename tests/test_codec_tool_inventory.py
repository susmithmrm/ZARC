# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import shutil
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from codec_tool_inventory import InventoryError, cache_paths, same_executable, tool_record


SAMPLE = (
    "CMAKE_C_COMPILER:FILEPATH=/usr/bin/gcc\n"
    "CMAKE_MAKE_PROGRAM:FILEPATH=/usr/bin/gmake\n"
    "_Python3_EXECUTABLE:INTERNAL=/usr/bin/python3\n"
)


class CodecToolInventoryTest(unittest.TestCase):
    def test_selected_cmake_paths(self):
        self.assertEqual(cache_paths(SAMPLE)["CMAKE_C_COMPILER"], "/usr/bin/gcc")

    def test_missing_and_relative_path_refused(self):
        with self.assertRaisesRegex(InventoryError, "incomplete"):
            cache_paths(SAMPLE.splitlines()[0])
        with self.assertRaisesRegex(InventoryError, "relative"):
            cache_paths(SAMPLE.replace("/usr/bin/gcc", "gcc"))

    def test_duplicate_identity_refused(self):
        with self.assertRaisesRegex(InventoryError, "ambiguous"):
            cache_paths(SAMPLE + "CMAKE_C_COMPILER:FILEPATH=/usr/bin/clang\n")

    def test_resolved_path_must_match_requested_compiler(self):
        same_executable(sys.executable, sys.executable)
        with self.assertRaisesRegex(InventoryError, "different compiler"):
            same_executable(sys.executable, None)

    def test_probe_real_tool(self):
        record = tool_record(sys.executable, "test interpreter")
        self.assertRegex(record["sha256"], r"^[a-f0-9]{64}$")
        self.assertEqual(record["resolved_path"], str(Path(sys.executable).resolve()))
        self.assertIn("Python ", record["version_banner"])

    def test_probe_unavailable_tool_refused(self):
        self.assertIsNone(shutil.which("zarc-nonexistent-fixture-tool"))
        with self.assertRaises(InventoryError):
            tool_record("zarc-nonexistent-fixture-tool", "invalid")


if __name__ == "__main__":
    unittest.main()
