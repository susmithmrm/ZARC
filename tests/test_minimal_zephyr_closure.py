# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from minimal_zephyr_closure import APP, REQUIRED_SYMBOLS, audit_link, compile_sources


class MinimalClosureTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve()
        self.repo, self.build, self.zephyr = [root / x for x in ("repo", "build", "zephyr")]
        self.build.mkdir()
        self.rows = []
        for scope, path in [(self.repo, p) for p in APP] + [(self.zephyr, "kernel/sched.c")]:
            self.add(scope, path)
        self.config = "CONFIG_PRINTK=y\nCONFIG_MULTITHREADING=y\n# CONFIG_FREERTOS is not set\n"
        self.map = "app/libapp.a(main.c.obj) app/libapp.a(control.c.obj) kernel/libkernel.a"
        self.symbols = "\n".join("0 T " + name for name in REQUIRED_SYMBOLS)

    def add(self, root, name):
        file = root / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text("fixture")
        self.rows.append({"directory": str(self.build), "file": str(file)})

    def test_scoped_positive(self):
        report = compile_sources(self.rows, self.repo, self.build, self.zephyr)
        self.assertEqual(set(report["project"]), APP)
        self.assertEqual(audit_link(self.config, self.map, self.symbols, self.symbols, self.map), 2)

    def test_refuses_parallel_project_source(self):
        self.add(self.repo, "src/scheduler.c")
        with self.assertRaisesRegex(ValueError, "unapproved"):
            compile_sources(self.rows, self.repo, self.build, self.zephyr)

    def test_refuses_hosted_freertos_source(self):
        self.add(self.repo, "ports/freertos_hosted/thermal.c")
        with self.assertRaisesRegex(ValueError, "FreeRTOS"):
            compile_sources(self.rows, self.repo, self.build, self.zephyr)

    def test_refuses_freertos_in_each_effective_link_input(self):
        baseline = [self.config, self.map, self.symbols, self.symbols, self.map]
        for index, extra in enumerate(["CONFIG_FREERTOS=y", "libFreeRTOS.a",
                                       "0 T xTaskCreate", "0 T vTaskStartScheduler", "libFreeRTOS.a"]):
            mutated = baseline[:]
            mutated[index] += "\n" + extra
            with self.subTest(extra=extra), self.assertRaisesRegex(ValueError, "FreeRTOS"):
                audit_link(*mutated)

    def test_refuses_missing_positive_zephyr_symbol(self):
        with self.assertRaisesRegex(ValueError, "missing required"):
            audit_link(self.config, self.map, self.symbols.replace("z_impl_k_sleep", ""), self.symbols, self.map)


if __name__ == "__main__":
    unittest.main()
