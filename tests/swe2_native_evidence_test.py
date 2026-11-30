# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from swe2_native_evidence import (EVIDENCE_COMMIT, committed_source, companion_paths, git_environment, indexed, inspect, inspect_source, read_settings,
                                  require_checkout_revision, requirement_allocations, safe_path, suite_inventory,
                                  verified_committed_source, verified_snapshot)
from wp01_graph import digest


class NativeEvidenceTests(unittest.TestCase):
    def test_missing_tamper_and_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            record = {"path": "native.map", "bytes": 3, "sha256": digest(b"abc")}
            self.assertEqual(inspect(root, record), "NOT_ARCHIVED")
            (root / "native.map").write_bytes(b"abc")
            self.assertEqual(inspect(root, record), "HASH_MATCH")
            (root / "native.map").write_bytes(b"abd")
            with self.assertRaisesRegex(ValueError, "digest"):
                inspect(root, record)

    def test_verified_snapshot_is_private_and_hash_bound(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as snapshot:
            root = Path(tmp)
            record = {"path": "native.elf", "bytes": 3, "sha256": digest(b"abc")}
            (root / "native.elf").write_bytes(b"abc")
            verified = verified_snapshot(root, record, snapshot)
            (root / "native.elf").write_bytes(b"abd")
            self.assertEqual(verified.read_bytes(), b"abc")
            with self.assertRaisesRegex(ValueError, "digest"):
                verified_snapshot(root, record, snapshot)

    def test_invalid_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("../outside", "/outside", "nested/../../outside", "a\\b"):
                with self.assertRaises(ValueError):
                    safe_path(Path(tmp), name)

    def test_escaping_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as outside:
            root = Path(tmp)
            link = root / "link"
            target = Path(outside) / "artifact"
            original = Path.resolve

            def resolve(path, *args, **kwargs):
                return target if path == link else original(path, *args, **kwargs)

            with mock.patch.object(Path, "resolve", resolve):
                with self.assertRaisesRegex(ValueError, "escapes root"):
                    safe_path(root, "link")

    def test_duplicate_requirement_ids_are_not_collapsed(self):
        requirements = [{"ID": "R1"}, {"ID": "R1"}]
        catalog = {"components": [{"id": "C1", "requirements": ["R1"]}]}
        with self.assertRaisesRegex(ValueError, "duplicate requirement ID"):
            requirement_allocations(requirements, catalog)

    def test_requirement_allocations_require_exact_partition(self):
        requirements = [{"ID": "R1"}, {"ID": "R2"}]
        catalog = {"components": [{"id": "C1", "requirements": ["R1", "R2"]}]}
        self.assertEqual(requirement_allocations(requirements, catalog), (2, 2))
        catalog["components"][0]["requirements"].append("R2")
        with self.assertRaisesRegex(ValueError, "duplicate primary allocation"):
            requirement_allocations(requirements, catalog)

    def test_duplicate_evidence(self):
        row = {"path": "file", "bytes": 0, "sha256": digest(b"")}
        with self.assertRaises(ValueError):
            indexed([row, row])

    def test_source_identity_accepts_checkout_newlines_but_rejects_content_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            env = git_environment()
            env.update({
                "GIT_CONFIG_COUNT": "1",
                "GIT_CONFIG_KEY_0": "safe.directory",
                "GIT_CONFIG_VALUE_0": str(root),
            })
            git = ["git", "-C", str(root)]
            subprocess.run(git + ["init", "--quiet"], check=True, env=env)
            subprocess.run(git + ["config", "user.name", "ZARC test"], check=True, env=env)
            subprocess.run(git + ["config", "user.email", "zarc-test@example.invalid"], check=True, env=env)
            subprocess.run(git + ["config", "commit.gpgsign", "false"], check=True, env=env)
            (root / ".gitattributes").write_text("* text=auto eol=lf\n", encoding="ascii")
            source = root / "Kconfig"
            canonical = b"config ZARC_TEST\n string \"fixture\"\n default \"ok\"\n"
            source.write_bytes(canonical)
            subprocess.run(git + ["add", ".gitattributes", "Kconfig"], check=True, env=env)
            subprocess.run(git + ["commit", "--quiet", "-m", "fixture"], check=True, env=env)
            record = {"path": "Kconfig", "bytes": len(canonical), "sha256": digest(canonical)}
            revision = subprocess.check_output(git + ["rev-parse", "HEAD"], env=env,
                                               text=True).strip()
            require_checkout_revision(root, revision)
            with self.assertRaisesRegex(ValueError, "source checkout commit differs"):
                require_checkout_revision(root, "0" * 40)
            with self.assertRaisesRegex(ValueError, "invalid expected commit"):
                require_checkout_revision(root, "HEAD")

            with mock.patch.dict(os.environ, {"GIT_DIR": str(root / "missing"),
                                               "GIT_WORK_TREE": str(root / "wrong"),
                                               "GIT_INDEX_FILE": str(root / "wrong-index"),
                                               "GIT_OBJECT_DIRECTORY": str(root / "wrong-objects")}):
                require_checkout_revision(root, revision)
                self.assertEqual(inspect_source(root, record), "HASH_MATCH")
            source.write_bytes(canonical.replace(b"fixture", b"uncommitted"))
            self.assertEqual(committed_source(root, revision, "Kconfig"), canonical)
            self.assertEqual(verified_committed_source(root, revision, record), canonical)
            with self.assertRaisesRegex(ValueError, "committed source digest/size mismatch"):
                verified_committed_source(root, revision, dict(record, sha256=digest(b"wrong")))
            with self.assertRaisesRegex(ValueError, "source checkout is not repository root"):
                (root / "nested").mkdir()
                require_checkout_revision(root / "nested", revision)

            source.write_bytes(canonical.replace(b"\n", b"\r\n"))
            self.assertEqual(inspect_source(root, record), "HASH_MATCH")

            source.write_bytes(canonical.replace(b"fixture", b"changed"))
            with self.assertRaisesRegex(ValueError, "working source differs"):
                inspect_source(root, record)

    def test_historical_companion_paths_are_bound_to_exact_revision_and_hash(self):
        rows = [{"path": "suite/zephyr/" + kind, "bytes": 3, "sha256": digest(b"abc")}
                for kind in (".config", "zephyr.dts", "zephyr.map", "zephyr.elf")]
        artifacts = indexed([dict(row, path="twister-out/" + row["path"]) for row in rows])
        self.assertEqual(companion_paths(rows, artifacts, EVIDENCE_COMMIT)[".config"],
                         "twister-out/suite/zephyr/.config")
        with self.assertRaisesRegex(ValueError, "not in build provenance"):
            companion_paths(rows, artifacts, "0" * 40)
        with self.assertRaisesRegex(ValueError, "provenance mismatch"):
            companion_paths([dict(rows[0], sha256=digest(b"bad"))] + rows[1:],
                            artifacts, EVIDENCE_COMMIT)
        current = [dict(row, path="twister-out/" + row["path"]) for row in rows]
        self.assertEqual(companion_paths(current, artifacts, "0" * 40)[".config"],
                         "twister-out/suite/zephyr/.config")

    def test_native_execution_status_not_promoted(self):
        rows = suite_inventory({"testsuites": [
            {"name": "executed", "status": "passed", "testcases": [{"status": "passed"}]},
            {"name": "compile_only", "status": "notrun", "testcases": [{"status": "notrun"}]},
            {"name": "unknown", "testcases": [{}]},
        ]})
        self.assertEqual([r["reported_status"] for r in rows], ["passed", "notrun", None])
        self.assertEqual(rows[1]["case_status_counts"], {"notrun": 1})
        self.assertEqual(rows[2]["cases_without_status"], 1)
        self.assertTrue(all(r["acceptance"] == "NOT_ASSERTED" for r in rows))
        with self.assertRaises(ValueError):
            suite_inventory({"testsuites": []})

    def test_config_unknown_and_conflict(self):
        self.assertEqual(read_settings("CONFIG_A=y\n# CONFIG_B is not set\n"),
                         {"CONFIG_A": "y", "CONFIG_B": "n"})
        with self.assertRaises(ValueError):
            read_settings("CONFIG_A=y\n# CONFIG_A is not set\n")


if __name__ == "__main__":
    unittest.main()
