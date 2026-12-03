# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import json
from pathlib import Path
import tempfile
import unittest
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from portability_dependency_gate import BOARDS, GCC, GENERATED, SUBJECTS, closure, digest, ninja_paths, object_for, reconcile


class DependencyRows(unittest.TestCase):
    def setUp(self):
        local = tempfile.TemporaryDirectory()
        self.addCleanup(local.cleanup)
        self.root = Path(local.name).resolve()
        self.repo, self.build, self.zephyr, self.sdk = [self.root / p for p in ("repo", "build", "zephyr", "sdk")]
        self.subject = "src/control.c"

    def file(self, root, rel, content="fixture"):
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def test_exact_record_rejects_stale_incomplete_and_duplicate(self):
        name = "CMakeFiles/app.dir/control.c.obj"
        base = f"{name}: #deps 2, deps mtime 123 (VALID)\n    /src/control.c\n    config.h\n\n"
        self.assertEqual(ninja_paths(base, name), ["/src/control.c", "config.h"])
        for bad in (base.replace("VALID", "STALE"), base.replace("#deps 2", "#deps 3"),
                    base.replace("config.h", "/src/control.c"), "deps not found"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                ninja_paths(bad, name)

    def test_compile_database_metadata_is_selected_not_executed(self):
        source = self.file(self.repo, self.subject)
        sdk = self.file(self.sdk, GCC)
        target = self.file(self.build, "CMakeFiles/app.dir/control.c.obj")
        obj = target.relative_to(self.build).as_posix()
        row = dict(file=str(source), directory=str(self.build),
                   arguments=[str(sdk), "-o", obj, "-c", str(source)])
        self.assertEqual(object_for([row], self.build, source, sdk), (obj, row["arguments"]))
        with self.assertRaisesRegex(ValueError, "exactly one"):
            object_for([row, row], self.build, source, sdk)
        row["arguments"][2] = "../../control.o"
        with self.assertRaisesRegex(ValueError, "location"):
            object_for([row], self.build, source, sdk)

    def test_generic_closure_and_vendor_refusal(self):
        src = self.file(self.repo, self.subject)
        api = self.file(self.repo, "include/zarc/control.h")
        self.file(self.build, GENERATED)
        stddef = self.file(self.sdk, "arm-zephyr-eabi/lib/gcc/arm-zephyr-eabi/12.2.0/include/stddef.h")
        stdint = self.file(self.sdk, "arm-zephyr-eabi/picolibc/include/stdint.h")
        deps = [str(src), str(api), GENERATED, str(stddef), str(stdint)]
        actual = closure(deps, self.subject, self.repo, self.build, self.zephyr, self.sdk)
        self.assertEqual(actual["project_sha256"], {self.subject: digest(src), "include/zarc/control.h": digest(api)})
        for root, private in ((self.repo, "ports/zephyr/board-private.h"),
                              (self.zephyr, "soc/nxp/driver-private.h"),
                              (self.root, "modules/hal/stm32/private.h"),
                              (self.build, "zephyr/private-board-config.h"),
                              (self.sdk, "arm-zephyr-eabi/picolibc/boards/private-board.h")):
            with self.subTest(private=private), self.assertRaisesRegex(ValueError, "unapproved"):
                closure(deps + [str(self.file(root, private))], self.subject,
                        self.repo, self.build, self.zephyr, self.sdk)
        with self.assertRaisesRegex(ValueError, "project closure"):
            closure([deps[0], *deps[2:]], self.subject, self.repo, self.build, self.zephyr, self.sdk)

    def test_two_boards_match_project_closure_not_generated_kconfig(self):
        roots = []
        for board in sorted(BOARDS):
            root = self.root / board
            roots.append(root)
            artifacts = {"board.txt": board, "zephyr-commit.txt": "z", "zarc-commit.txt": "s", "zephyr-frozen.yml": "manifest"}
            for file, payload in artifacts.items():
                self.file(root, file, payload)
            subjects = {}
            for n, source in enumerate(SUBJECTS):
                raw = self.file(root, f"portable-deps-{n}.txt", board)
                subjects[source] = {"project_sha256": {source: "common"},
                                    "infrastructure_sha256": {"build:" + GENERATED: board},
                                    "ninja_output_sha256": digest(raw)}
            self.file(root, "portable-dependency-gate.json", json.dumps({
                "schema": 1, "board": board, "source_commit": "s", "zephyr_commit": "z",
                "manifest_sha256": digest(root / "zephyr-frozen.yml"), "subjects": subjects,
                "physical_execution": "NOT RUN"}))
        self.assertEqual(reconcile(roots)["result"], "SELECTED_GENERIC_DEPENDENCIES_MATCH")
        record = roots[0] / "portable-dependency-gate.json"
        report = json.loads(record.read_text())
        report["subjects"][self.subject]["project_sha256"][self.subject] = "different"
        record.write_text(json.dumps(report))
        with self.assertRaisesRegex(ValueError, "project dependency mismatch"):
            reconcile(roots)


if __name__ == "__main__":
    unittest.main()
