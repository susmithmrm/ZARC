# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Compile and execute the candidate SDK example using unchanged portable core."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "apps/sdk-template"


class SDKTemplateTests(unittest.TestCase):
    def test_separate_objects_and_unchanged_core(self):
        for pack in (None, 1, 2, 3):
            with self.subTest(pack=pack):
                self.build_pack(pack)

    def test_unknown_pack_selection_is_rejected(self):
        compiler = shutil.which(os.environ.get("CC", "cc"))
        self.assertIsNotNone(compiler)
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run([compiler, "-std=c17", "-DZARC_SDK_DOMAIN_PACK=99",
                                     "-I", str(ROOT / "include"), "-I", str(SAMPLE),
                                     "-c", str(SAMPLE / "selftest.c"), "-o",
                                     str(Path(directory) / "invalid.o")],
                                    capture_output=True, text=True, timeout=30)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Unknown synthetic domain pack", result.stderr)

    def build_pack(self, pack):
        compiler = shutil.which(os.environ.get("CC", "cc"))
        self.assertIsNotNone(compiler, "SDK example requires a C17-compatible compiler")
        core = ROOT / "src/composition.c"
        before = hashlib.sha256(core.read_bytes()).hexdigest()
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            objects = []
            for index, src in enumerate((core, SAMPLE / "service.c",
                                         SAMPLE / "virtual_provider.c", SAMPLE / "selftest.c")):
                obj = tmp / f"{index}.o"
                flags = ([f"-DZARC_SDK_DOMAIN_PACK={pack}"]
                         if pack is not None and src == SAMPLE / "selftest.c" else [])
                subprocess.run([compiler, "-std=c17", "-Wall", "-Wextra", "-Werror",
                                *flags, "-pedantic", "-I", str(ROOT / "include"),
                                "-I", str(SAMPLE), "-c", str(src), "-o", str(obj)],
                               check=True, timeout=30)
                objects.append(obj)
            executable = tmp / ("example.exe" if os.name == "nt" else "example")
            subprocess.run([compiler, *map(str, objects), "-o", str(executable)],
                           check=True, timeout=30)
            subprocess.run([str(executable)], check=True, timeout=10)
        self.assertEqual(hashlib.sha256(core.read_bytes()).hexdigest(), before)


if __name__ == "__main__":
    unittest.main()
