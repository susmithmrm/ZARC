# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from swe2_build_graph import classify, match_archive, recorded_artifact, resolved_inputs
from swe2_native_evidence import indexed
from wp01_graph import digest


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

    def test_conflicting_duplicate_compilation_records_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            build = root / "build"
            row = {"directory": str(build), "file": "../src/main.c", "output": "main.o",
                   "command": "cc -O0"}
            conflict = {**row, "command": "cc -O2"}
            with self.assertRaisesRegex(ValueError, "conflicting compilation records"):
                classify([row, conflict], build, root, root)

    def test_archive_unique_and_ambiguous(self):
        rows = [{"source": "src/main.c", "object": "app/main.c.obj"},
                {"source": "src/one.c", "object": "app/one.c.obj"},
                {"source": "src/two.c", "object": "app/two.c.obj"}]
        result, unmatched = match_archive(rows, ["main.c.obj", "one.c.obj", "one.c.obj", "other.c.obj"])
        self.assertEqual([x["status"] for x in result],
                         ["ARCHIVE_MEMBER_MATCH", "AMBIGUOUS", "NOT_IDENTIFIED"])
        self.assertEqual(unmatched, ["one.c.obj", "one.c.obj", "other.c.obj"])

    def test_graph_inputs_require_same_run_provenance(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build = root / "build"
            build.mkdir()
            (build / "build.ninja").write_bytes(b"rule cc\n")
            row = {"path": "build/build.ninja", "bytes": 8, "sha256": digest(b"rule cc\n")}
            artifacts = indexed([row])
            self.assertEqual(recorded_artifact(root, build, "build.ninja", artifacts)[0], row["path"])
            with self.assertRaisesRegex(ValueError, "missing or unverifiable"):
                recorded_artifact(root, build, "build.ninja", indexed([]))
            (build / "build.ninja").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "digest"):
                recorded_artifact(root, build, "build.ninja", artifacts)

    def test_resolved_configuration_inputs_bind_same_run_artifacts(self):
        repository = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            build = root / "build"
            manifest_name = "config/targets/native-sim-companion.json"
            manifest = root / manifest_name
            manifest.parent.mkdir(parents=True)
            manifest.write_bytes((repository / manifest_name).read_bytes())
            source = indexed([{"path": manifest_name, "bytes": len(manifest.read_bytes()),
                               "sha256": digest(manifest.read_bytes())}])
            data = {".config": b'CONFIG_ZARC_REFERENCE_PROFILE="companion"\nCONFIG_NVS=y\nCONFIG_PM_DEVICE_RUNTIME=y\nCONFIG_ZBUS=y\n',
                    "zephyr.dts": b"/dts-v1/;\n", "zephyr.map": b"map fixture\n",
                    "zephyr.elf": b"elf fixture"}
            rows = []
            for name, raw in data.items():
                path = build / "zephyr" / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(raw)
                rows.append({"path": path.relative_to(root).as_posix(), "bytes": len(raw), "sha256": digest(raw)})
            result = resolved_inputs(root, build, "companion", source, indexed(rows))
            self.assertEqual(result["status"], "CONFIGURED_BUILD_INPUTS_RECONCILED_NOT_ADMITTED")
            self.assertEqual(set(result["native_artifacts"]), set(data))
            self.assertEqual(result["candidate_projection"]["identity_stages"]["deployed"], "UNRESOLVED")
            self.assertEqual(len(result["candidate_projection"]["services"]), 4)
            with self.assertRaisesRegex(ValueError, "missing or unverifiable"):
                resolved_inputs(root, build, "companion", source, indexed(rows[:-1]))
            (build / "zephyr/zephyr.dts").write_bytes(b"tampered")
            with self.assertRaisesRegex(ValueError, "digest"):
                resolved_inputs(root, build, "companion", source, indexed(rows))

    def test_missing_output_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaises(ValueError):
                classify([{"file": "main.c"}], root, root, root)


if __name__ == "__main__":
    unittest.main()
