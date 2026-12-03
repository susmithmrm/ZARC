# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from build_provenance_manifest import BOARDS, REQUIRED, SDK_ARCHIVE, SHARED_PATHS, bundle, canonical, digest, main


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True)


class BuildManifestTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.repo = self.root / "source"
        self.repo.mkdir()
        git(self.repo, "init", "-q")
        git(self.repo, "config", "user.name", "Fixture")
        git(self.repo, "config", "user.email", "fixture@example.invalid")
        for path in SHARED_PATHS:
            p = self.repo / path
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(path)
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-qm", "Fixture only")
        self.rev = git(self.repo, "rev-parse", "HEAD").strip()
        self.inputs = self.root / "evidence"
        self.inputs.mkdir()
        self.first = self.inputs / ("build-only-" + BOARDS[0])
        for board in BOARDS:
            folder = self.inputs / ("build-only-" + board)
            folder.mkdir()
            for name in REQUIRED:
                (folder / name).write_text("fixture\n")
            for name, value in {
                "board.txt": board, "zarc-commit.txt": self.rev, "zephyr-commit.txt": "e" * 40,
                "disposition.txt": "BUILD_ONLY; PHYSICAL_EXECUTION_NOT_RUN; NO_QUALIFICATION",
                "common-source-blobs.txt": git(self.repo, "ls-files", "-s", *SHARED_PATHS),
                "zephyr-sdk-sha256.sum": "c" * 64 + "  " + SDK_ARCHIVE + "\n",
                "zephyr.elf": "ELF fixture for " + board,
                "compiler.txt": "Fixture toolchain 1.0\n",
            }.items():
                (folder / name).write_text(value)
            board_facts = {"schema": 1, "board": board, "source_commit": self.rev,
                           "zephyr_commit": "e" * 40, "physical_execution": "NOT RUN",
                           "qualification_asserted": False, "artifact_sha256": {
                               k: digest((folder / k).read_bytes())
                               for k in (".config", "zephyr.dts", "zephyr.elf", "zephyr.map")}}
            for name in ("native-facts.json", "native-memory-evidence.json"):
                (folder / name).write_text(json.dumps(board_facts))
            self.checksums(folder)

    @staticmethod
    def checksums(folder):
        (folder / "SHA256SUMS").write_text("".join(
            digest(p.read_bytes()) + "  " + p.name + "\n"
            for p in sorted(folder.iterdir()) if p.name != "SHA256SUMS"))

    def test_cli_builds_reproducible_manifests(self):
        direct = bundle(self.repo, self.rev, self.inputs)
        with patch.object(sys, "argv", ["tool", "--checkout", str(self.repo), "--commit", self.rev, str(self.inputs)]):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                main()
            self.assertEqual(direct, json.loads(out.getvalue()))
        self.assertEqual(direct["release_admission"], "OPEN")
        self.assertEqual(direct["physical_execution"], "NOT RUN")
        variants = direct["variants"]
        self.assertEqual([x["manifest"]["board"] for x in variants], list(BOARDS))
        for item in variants:
            self.assertEqual(item["manifest_sha256"], digest(canonical(item["manifest"])))
        self.assertNotEqual(variants[0]["manifest"]["image"], variants[1]["manifest"]["image"])

    def test_reject_stale_checkout_and_dirty_source(self):
        with self.assertRaisesRegex(ValueError, "exact checkout revision"):
            bundle(self.repo, "0" * 40, self.inputs)
        (self.repo / SHARED_PATHS[0]).write_text("different\n")
        with self.assertRaisesRegex(ValueError, "not clean"):
            bundle(self.repo, self.rev, self.inputs)

    def test_tampered_and_unhashed_artifacts_refused(self):
        p = self.first / "zephyr.elf"
        p.write_text("changed")
        with self.assertRaisesRegex(ValueError, "artifact digest mismatch"):
            bundle(self.repo, self.rev, self.inputs)
        self.checksums(self.first)
        with self.assertRaisesRegex(ValueError, "different build artifacts"):
            bundle(self.repo, self.rev, self.inputs)
        (self.first / "new-uncovered.txt").write_text("not tracked")
        with self.assertRaisesRegex(ValueError, "checksum coverage mismatch"):
            bundle(self.repo, self.rev, self.inputs)

    def test_reject_wrong_source_blob_even_when_rehashed(self):
        p = self.first / "common-source-blobs.txt"
        mode, _, tail = p.read_text().split(" ", 2)
        p.write_text(" ".join((mode, "d" * 40, tail)))
        self.checksums(self.first)
        with self.assertRaisesRegex(ValueError, "build sources do not match checkout"):
            bundle(self.repo, self.rev, self.inputs)

    def test_reject_rehashed_mixed_artifact_revision(self):
        p = self.first / "native-memory-evidence.json"
        record = json.loads(p.read_bytes())
        record["source_commit"] = "d" * 40
        p.write_text(json.dumps(record))
        self.checksums(self.first)
        with self.assertRaisesRegex(ValueError, "report identity"):
            bundle(self.repo, self.rev, self.inputs)

    def test_refuse_checksum_paths_outside_bundle(self):
        p = self.first / "SHA256SUMS"
        p.write_text(p.read_text() + "0" * 64 + "  ../unrelated\n")
        with self.assertRaisesRegex(ValueError, "malformed artifact checksum"):
            bundle(self.repo, self.rev, self.inputs)


if __name__ == "__main__":
    unittest.main()
