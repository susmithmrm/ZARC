# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import errno
import hashlib
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import build_evidence
from dependency_boundary import dependency_errors
import evidence_io
from evidence_io import atomic_write, checked_output, dumps, loads, read_bytes_confined
from hil_observations import evaluate


class ConfinedReadTests(unittest.TestCase):
    def test_final_symlink_is_rejected_even_when_target_is_inside_root(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            target = root / "target.bin"
            link = root / "artifact.bin"
            target.write_bytes(b"must not be read through a final symlink")
            try:
                link.symlink_to(target)
            except (OSError, NotImplementedError):
                # Model a followed open when symlink privilege and O_NOFOLLOW are unavailable.
                descriptor = os.open(target, os.O_RDONLY | getattr(os, "O_BINARY", 0))
                original_resolve = Path.resolve

                def resolve(candidate, *args, **kwargs):
                    if candidate == link:
                        return original_resolve(target, *args, **kwargs)
                    return original_resolve(candidate, *args, **kwargs)

                with mock.patch.object(evidence_io.os, "O_NOFOLLOW", 0, create=True), \
                        mock.patch.object(evidence_io.os, "open", return_value=descriptor), \
                        mock.patch.object(Path, "resolve", resolve):
                    with self.assertRaises((OSError, ValueError)):
                        read_bytes_confined(root, link)
            else:
                with self.assertRaises((OSError, ValueError)):
                    read_bytes_confined(root, link)

    def test_check_open_replacement_cannot_escape_without_nofollow(self):
        with tempfile.TemporaryDirectory() as directory, \
                tempfile.TemporaryDirectory() as outside_directory:
            root = Path(directory).resolve()
            artifact = root / "artifact.bin"
            outside = Path(outside_directory).resolve() / "artifact.bin"
            artifact.write_bytes(b"inside")
            outside.write_bytes(b"outside secret")
            original_open = os.open
            original_resolve = Path.resolve
            swapped = False

            def resolve(candidate, *args, **kwargs):
                if candidate == artifact and swapped:
                    return original_resolve(outside, *args, **kwargs)
                return original_resolve(candidate, *args, **kwargs)

            def open_after_resolution_check(path, flags, *args, **kwargs):
                nonlocal swapped
                if Path(path) == artifact:
                    # The attacker replaces the checked regular file with a
                    # final symlink immediately before the kernel open.
                    self.assertEqual(original_resolve(artifact, strict=True), artifact)
                    swapped = True
                    return original_open(outside, flags)
                return original_open(path, flags, *args, **kwargs)

            with mock.patch.object(evidence_io.os, "O_NOFOLLOW", 0, create=True), \
                    mock.patch.object(evidence_io.os, "open", side_effect=open_after_resolution_check), \
                    mock.patch.object(Path, "resolve", resolve):
                with self.assertRaisesRegex(
                        ValueError, "escapes confined root|changed while opening"):
                    read_bytes_confined(root, artifact)
            self.assertTrue(swapped, "the check/open replacement was not exercised")


_DESCENDANT_CODE = """
import os
import sys
import time
time.sleep(float(sys.argv[2]))
with open(sys.argv[1], "w", encoding="ascii") as marker:
    marker.write(str(os.getpid()))
"""

_SPAWN_AND_EXIT_CODE = """
import subprocess
import sys
subprocess.Popen(
    [sys.executable, "-c", sys.argv[1], sys.argv[2], sys.argv[3]],
    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL, close_fds=True)
"""

_SPAWN_AND_EXCEED_CODE = """
import os
import subprocess
import sys
import time
subprocess.Popen(
    [sys.executable, "-c", sys.argv[1], sys.argv[2], sys.argv[3]],
    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL, close_fds=True)
os.write(1, b"x" * 65536)
time.sleep(30)
"""


@unittest.skipUnless(os.name in ("nt", "posix"),
                     "Windows Job Objects and POSIX process groups are unavailable")
class CheckedOutputTests(unittest.TestCase):
    marker_delay = 1.0
    survival_wait = 2.5

    def assert_descendant_stays_killed(self, marker):
        deadline = time.monotonic() + self.survival_wait
        appeared = False
        while time.monotonic() < deadline:
            if marker.exists():
                appeared = True
                break
            time.sleep(0.05)
        if appeared:
            # Let the marker writer close before Windows temporary cleanup.
            time.sleep(0.1)
        self.assertFalse(appeared, "descendant survived its checked subprocess: " + str(marker))

    def spawn_command(self, marker, parent_code):
        return [sys.executable, "-c", parent_code, _DESCENDANT_CODE,
                str(marker), str(self.marker_delay)]

    def test_output_above_tiny_cap_is_rejected_promptly(self):
        command = [sys.executable, "-c",
                   "import os,time\nos.write(1,b'x'*4096)\ntime.sleep(30)"]
        started = time.monotonic()
        with self.assertRaisesRegex(ValueError, "output exceeds limit"):
            checked_output(command, max_output=64, timeout=4)
        self.assertLess(time.monotonic() - started, 2.5,
                        "output limit did not terminate the producer promptly")

    def test_output_limit_kills_descendants(self):
        with tempfile.TemporaryDirectory() as directory:
            marker = Path(directory) / "descendant-survived"
            with self.assertRaisesRegex(ValueError, "output exceeds limit"):
                checked_output(self.spawn_command(marker, _SPAWN_AND_EXCEED_CODE),
                               max_output=64, timeout=10)
            self.assert_descendant_stays_killed(marker)

    def test_clean_parent_exit_kills_descendants(self):
        with tempfile.TemporaryDirectory() as directory:
            marker = Path(directory) / "descendant-survived"
            self.assertEqual(
                checked_output(self.spawn_command(marker, _SPAWN_AND_EXIT_CODE), timeout=5),
                b"")
            self.assert_descendant_stays_killed(marker)


class AtomicWriteTests(unittest.TestCase):
    def test_new_target_is_created_with_private_permissions(self):
        with tempfile.TemporaryDirectory() as directory:
            artifact = Path(directory) / "nested" / "artifact"
            self.assertFalse(artifact.exists())
            atomic_write(artifact, b"")
            self.assertEqual(artifact.read_bytes(), b"")
            before = artifact.stat()
            if os.name == "posix":
                self.assertEqual(stat.S_IMODE(before.st_mode) & 0o077, 0)
            atomic_write(artifact, "next")
            self.assertEqual(artifact.read_bytes(), b"next")
            self.assertEqual(stat.S_IMODE(artifact.stat().st_mode),
                             stat.S_IMODE(before.st_mode))
            self.assertEqual(list(artifact.parent.iterdir()), [artifact])

    def test_existing_mode_is_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            artifact = Path(directory) / "artifact"
            artifact.write_bytes(b"previous")
            os.chmod(artifact, 0o640)
            before = stat.S_IMODE(artifact.stat().st_mode)
            atomic_write(artifact, b"next")
            after = stat.S_IMODE(artifact.stat().st_mode)
            self.assertEqual(after, before)
            if os.name != "nt":
                self.assertEqual(after, 0o640)
            self.assertEqual(artifact.read_bytes(), b"next")

    def test_existing_xattrs_are_preserved(self):
        if not all(hasattr(os, name) for name in ("getxattr", "setxattr", "listxattr")):
            self.skipTest("extended attributes are unavailable on this platform")
        with tempfile.TemporaryDirectory() as directory:
            artifact = Path(directory) / "artifact"
            name = b"user.zarc.evidence_io_test"
            value = b"preserve this xattr"
            artifact.write_bytes(b"previous")
            try:
                os.setxattr(artifact, name, value)
            except OSError as error:
                unsupported = {errno.ENOSYS, errno.ENOTSUP, errno.EOPNOTSUPP}
                if error.errno in unsupported:
                    self.skipTest("the filesystem does not support extended attributes")
                raise
            atomic_write(artifact, b"next")
            self.assertEqual(os.getxattr(artifact, name), value)
            self.assertIn(os.fsdecode(name), os.listxattr(artifact))

    def test_acl_metadata_round_trip_is_structural(self):
        security = b"synthetic DACL security descriptor"
        security_calls = []
        set_calls = []

        def get_file_security(filename, information, buffer, length, size):
            security_calls.append((filename, information, buffer, length))
            size._obj.value = len(security)
            if buffer is not None:
                evidence_io.ctypes.memmove(buffer, security, len(security))
            return 1

        def set_file_security(filename, information, buffer):
            if hasattr(buffer, "raw"):
                payload = buffer.raw[:len(security)]
            else:
                payload = evidence_io.ctypes.string_at(buffer.value, len(security))
            set_calls.append((filename, information, payload))
            return 1

        kernel = mock.Mock()
        advapi = mock.Mock()
        advapi.GetFileSecurityW.side_effect = get_file_security
        advapi.SetFileSecurityW.side_effect = set_file_security

        def win_dll(name, use_last_error):
            return kernel if name == "kernel32" else advapi

        with tempfile.TemporaryDirectory() as directory:
            artifact = Path(directory) / "artifact"
            artifact.write_bytes(b"previous")
            with mock.patch.object(evidence_io.os, "name", "nt"), \
                    mock.patch.object(evidence_io.ctypes, "WinDLL", side_effect=win_dll,
                                      create=True), \
                    mock.patch.object(evidence_io.os, "listxattr", return_value=[], create=True):
                metadata = evidence_io._metadata(artifact)
                self.assertEqual(metadata["security"], security)
                evidence_io._restore_metadata(artifact, metadata)

        self.assertEqual(len(security_calls), 2)
        self.assertTrue(all(call[1] == 7 for call in security_calls),
                        "ACL metadata must request owner, group, and DACL information")
        self.assertEqual(set_calls, [(str(artifact), 7, security)])


class BuildEvidenceSourceTests(unittest.TestCase):
    def repository(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name).resolve()
        env = os.environ.copy()
        env.update({
            "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": "safe.directory",
            "GIT_CONFIG_VALUE_0": str(root),
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
        })
        git = ["git", "-C", str(root)]

        def run(*args):
            return subprocess.run(git + list(args), check=True, env=env,
                                  capture_output=True).stdout

        run("init", "--quiet")
        run("config", "user.name", "ZARC test")
        run("config", "user.email", "zarc-test@example.invalid")
        run("config", "commit.gpgsign", "false")
        run("config", "core.autocrlf", "false")
        run("config", "core.filemode", "true")
        return root, run

    @staticmethod
    def commit(run, *paths):
        run("add", "--", *paths)
        run("commit", "--quiet", "-m", "fixture")

    def test_inventory_hashes_committed_lf_blob_for_crlf_clean_worktree(self):
        root, run = self.repository()
        (root / ".gitattributes").write_bytes(b"* text=auto eol=lf\n")
        canonical = b"VALUE=OK\nSECOND=LINE\n"
        source = root / "source.txt"
        source.write_bytes(canonical)
        self.commit(run, ".gitattributes", "source.txt")
        source.write_bytes(canonical.replace(b"\n", b"\r\n"))
        build = root / "build"
        build.mkdir()
        (build / "zephyr.elf").write_bytes(b"fixture")

        record = build_evidence.inventory(root, build, "fixture")
        self.assertTrue(record["tracked_source_clean"])
        row = next(row for row in record["source"] if row["path"] == "source.txt")
        self.assertEqual(row["sha256"], hashlib.sha256(canonical).hexdigest())
        self.assertEqual(row["bytes"], len(canonical))
        self.assertNotEqual(source.read_bytes(), canonical)

    def test_inventory_rejects_executable_mode_drift_with_filemode_enabled(self):
        root, run = self.repository()
        (root / ".gitattributes").write_bytes(b"* text=auto eol=lf\n")
        source = root / "source.txt"
        source.write_bytes(b"VALUE=OK\n")
        self.commit(run, ".gitattributes", "source.txt")
        build = root / "build"
        build.mkdir()
        (build / "zephyr.elf").write_bytes(b"fixture")
        original_stat = Path.stat

        def executable_stat(path, *args, **kwargs):
            info = original_stat(path, *args, **kwargs)
            if path == source:
                return SimpleNamespace(st_mode=info.st_mode | 0o111)
            return info

        with mock.patch.object(Path, "stat", executable_stat):
            record = build_evidence.inventory(root, build, "fixture")
        self.assertFalse(record["tracked_source_clean"],
                         "executable-mode drift must make source evidence inadmissible")

    def test_git_state_change_during_source_collection_is_rejected(self):
        root, run = self.repository()
        (root / "source.txt").write_bytes(b"VALUE=OK\n")
        self.commit(run, "source.txt")
        original_index = build_evidence._tracked_index
        calls = 0

        def changing_index(checkout):
            nonlocal calls
            calls += 1
            result = original_index(checkout)
            if calls == 2:
                result = dict(result)
                result[b"injected-during-collection"] = (b"100644", b"0" * 40)
            return result

        with mock.patch.object(build_evidence, "_tracked_index",
                               side_effect=changing_index) as tracked_index:
            with self.assertRaisesRegex(ValueError, "Git identity changed during source inventory"):
                build_evidence._source_state(root)
        self.assertEqual(tracked_index.call_count, 2)


class BoundaryAndHILTests(unittest.TestCase):
    def test_clang_forwarded_private_include_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "src").mkdir()
            (root / "src" / "core.c").write_text("int core(void) { return 0; }\n",
                                                 encoding="ascii")
            entry = {
                "directory": str(root),
                "file": "src/core.c",
                "arguments": ["clang", "-Xclang", "-include", "-Xclang",
                              "vendor/private.h", "-c", "src/core.c"],
            }
            errors, _ = dependency_errors([entry], root)
            self.assertTrue(any("private include path vendor/private.h" in error
                                for error in errors), errors)

    def test_hil_json_true_does_not_satisfy_expected_integer_one(self):
        plan = loads(dumps({
            "board": "synthetic",
            "firmware_sha256": "a" * 64,
            "configuration": "synthetic",
            "instrument": "fixture",
            "clock": "fixture",
            "procedure": "fixture",
            "max_feedback_ms": 10,
            "expected_value": 1,
        }))
        prefix = ('[{"event":"admitted","time_ms":0},'
                  '{"event":"link_disconnected","time_ms":1},')
        suffix = (',"quality":"VALID","source":"independent_instrument"}]')
        for token, verdict in (("true", "FAIL"), ("1", "PASS")):
            with self.subTest(token=token):
                events = loads(prefix + '{"event":"feedback","time_ms":9,"value":'
                               + token + suffix)
                if token == "true":
                    self.assertIs(type(events[2]["value"]), bool)
                self.assertEqual(evaluate(plan, events)["verdict"], verdict)


if __name__ == "__main__":
    unittest.main()
