# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from swe2_build_graph import classify, match_archive


class GraphTests(unittest.TestCase):
    def test_compile_classification_and_duplicates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            build = root / "build"
            zephyr = Path(tmp) / "zephyr"
            row = {"directory": str(build), "file": "../src/main.c", "output": "app/main.c.obj",
                   "command": "not used by analyzer"}
            db = [row, row.copy(), {"directory": str(build), "file": "generated.c", "output": "g.obj"},
                  {"directory": str(build), "file": str(zephyr / "kernel/init.c"), "output": "z.obj"}]
            result = classify(db, build, root, zephyr)
            self.assertEqual(result["project"], [{"source": "src/main.c", "object": "app/main.c.obj"}])
            self.assertEqual(len(result["generated"]), 1)
            self.assertEqual(len(result["zephyr"]), 1)
            self.assertNotIn("command", str(result))
            row["output"] = "../../outside.o"
            with self.assertRaises(ValueError):
                classify([row], build, root, zephyr)

    def test_archive_unique_and_ambiguous(self):
        rows = [{"source": "src/main.c", "object": "app/main.c.obj"},
                {"source": "src/one.c", "object": "app/one.c.obj"},
                {"source": "src/two.c", "object": "app/two.c.obj"}]
        result, unmatched = match_archive(rows, ["main.c.obj", "one.c.obj", "one.c.obj", "other.c.obj"])
        self.assertEqual([x["status"] for x in result],
                         ["ARCHIVE_MEMBER_MATCH", "AMBIGUOUS", "NOT_IDENTIFIED"])
        self.assertEqual(unmatched, ["one.c.obj", "one.c.obj", "other.c.obj"])

    def test_missing_output_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaises(ValueError):
                classify([{"file": "main.c"}], root, root, root)


if __name__ == "__main__":
    unittest.main()
