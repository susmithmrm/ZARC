import subprocess
import sys
import tempfile
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from dependency_boundary import dependency_errors


class DependencyBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "src").mkdir()
        (self.root / "include" / "zarc").mkdir(parents=True)
        (self.root / "platform" / "zephyr" / "adapters").mkdir(parents=True)
        (self.root / "src" / "core.c").write_text('#include "zarc/core.h"\n')
        (self.root / "include" / "zarc" / "core.h").write_text("#include <stdint.h>\n")

    def tearDown(self):
        self.temp.cleanup()

    def command(self, source="src/core.c", *flags):
        return {"directory": str(self.root), "file": source,
                "arguments": ["cc", *flags, "-c", source]}

    def test_generic_source_and_native_adapter_compile_separately(self):
        adapter = self.command("platform/zephyr/adapters/device.c",
                               "-Iinclude", "-Iplatform/zephyr/adapters")
        errors, summary = dependency_errors(
            [self.command("src/core.c", "-Iinclude"), adapter], self.root)
        self.assertEqual(errors, [])
        self.assertEqual(summary["selected_targets"], "NOT_ASSERTED")

    def test_private_platform_include_path_in_generic_compile_fails(self):
        errors, _ = dependency_errors(
            [self.command("src/core.c", "-Iinclude", "-Iplatform/vendor/private/include")], self.root)
        self.assertTrue(any("private include path" in error for error in errors))

    def test_forced_private_header_fails(self):
        errors, _ = dependency_errors(
            [self.command("src/core.c", "-Iinclude", "-include",
                          "vendor/chip/private_config.h")], self.root)
        self.assertTrue(any("private include path" in error for error in errors))

    def test_private_header_reference_in_generic_source_fails(self):
        (self.root / "src" / "core.c").write_text('#include "vendor/chip/registers.h"\n')
        errors, _ = dependency_errors([self.command("src/core.c", "-Iinclude")], self.root)
        self.assertTrue(any("private header include" in error for error in errors))

    def test_line_spliced_private_include_fails(self):
        (self.root / "src" / "core.c").write_text(
            '#include \\\n "vendor/chip/registers.h"\n', encoding="utf-8")
        errors, _ = dependency_errors([self.command("src/core.c", "-Iinclude")], self.root)
        self.assertTrue(any("private header include" in error for error in errors))

    def test_msvc_external_include_forms_fail(self):
        for flags in (("/external:I", "platform/vendor/include"),
                      ("/external:Iplatform/vendor/include",),
                      ("/I", r"C:\repo\platform\include")):
            with self.subTest(flags=flags):
                entry = self.command("src/core.c", *flags)
                entry["arguments"][0] = "cl.exe"
                errors, _ = dependency_errors([entry], self.root)
                self.assertTrue(any("private include path" in error for error in errors))

    def test_response_files_and_ambiguous_windows_commands_fail_closed(self):
        entries = [
            self.command("src/core.c", "@flags.rsp"),
            {"directory": str(self.root), "file": "src/core.c",
             "command": "cc @flags.rsp -c src/core.c"},
            {"directory": str(self.root), "file": "src/core.c",
             "command": r'cl.exe /I"C:\repo\platform\include" /c src\core.c'},
        ]
        for entry in entries:
            with self.subTest(entry=entry):
                errors, _ = dependency_errors([entry], self.root)
                self.assertTrue(errors)
        self.assertTrue(any("response files" in error for error in
                            dependency_errors([entries[0]], self.root)[0]))
        self.assertTrue(any("ambiguous Windows" in error for error in
                            dependency_errors([entries[2]], self.root)[0]))

    def test_command_strings_are_parsed_without_losing_private_paths(self):
        entry = {"directory": str(self.root), "file": "src/core.c",
                 "command": 'cc -I "platform/vendor/include" -c src/core.c'}
        errors, _ = dependency_errors([entry], self.root)
        self.assertTrue(any("private include path" in error for error in errors))
        entry["command"] = 'cc -I "include" -c src/core.c'
        self.assertEqual(dependency_errors([entry], self.root)[0], [])

    def test_cli_rejects_duplicate_and_nonfinite_json(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as d:
            database = Path(d) / "compile_commands.json"
            for raw in ('[{"file":"src/a.c","file":"src/b.c"}]', "[NaN]"):
                with self.subTest(raw=raw):
                    database.write_text(raw, encoding="utf-8")
                    result = subprocess.run([sys.executable,
                        str(root / "tools/dependency_boundary.py"), "--compile-commands",
                        str(database), "--root", str(self.root)], capture_output=True,
                        text=True, check=False)
                    self.assertEqual(result.returncode, 1)
                    self.assertIn("JSON", result.stdout)

    def test_missing_generic_translation_unit_fails(self):
        errors, _ = dependency_errors(
            [self.command("platform/zephyr/adapters/device.c")], self.root)
        self.assertTrue(any("no generic src/*.c" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
