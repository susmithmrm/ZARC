# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / "tools/ai_engineering_preflight.py"
sys.path.insert(0, str(TOOL.parent))
from ai_engineering_preflight import POLICY, PUBLIC, RESTRICTED, evaluate

BASE = "a" * 40
DATA = b"synthetic:\nfixture public text\n"
LOCATION = "fixture-eu"
PURPOSE = "offline-summary-preview"
PROVIDER = "fixture-provider"


def approval(revision=BASE, data=DATA):
    return dict(policy=POLICY, reviewer="fixture-reviewer", decision="APPROVE_SYNTHETIC",
                provider=PROVIDER, location=LOCATION, purpose=PURPOSE, revision=revision,
                path=PUBLIC, sha256=hashlib.sha256(data).hexdigest(), issued_ms=1, expires_ms=100)


class Preflight(unittest.TestCase):
    def fail_reader(self, revision, path):
        self.fail("denied cases must not read the target")

    def test_scoped_valid_review(self):
        r = evaluate(PUBLIC, PROVIDER, LOCATION, PURPOSE, BASE, 100, approval(), lambda *_: DATA)
        self.assertEqual(r["status"], "PERMITTED_DRY_RUN_ONLY")
        self.assertEqual(r["approval_evidence"]["reviewer"], "fixture-reviewer")
        self.assertFalse(r["external_use_authorized"])
        self.assertFalse(r["data_transmitted"])
        self.assertNotIn(DATA.decode(), json.dumps(r))

    def test_classification_or_location_blocks_without_read(self):
        for path, dest, reason in ((RESTRICTED, LOCATION, "RESTRICTED_DATA"),
                                    ("docs/confidential.txt", LOCATION, "UNCLASSIFIED_DATA"),
                                    ("../" + PUBLIC, LOCATION, "UNCLASSIFIED_DATA"),
                                    (PUBLIC, "undeclared-region", "DESTINATION_OR_PURPOSE_OUT_OF_SCOPE")):
            with self.subTest(path=path, dest=dest):
                self.assertEqual(evaluate(path, PROVIDER, dest, PURPOSE, BASE, 2, approval(),
                                          self.fail_reader)["reason"], reason)

    def test_approval_scope_time_and_content_binding(self):
        for ap in (None, dict(approval(), reviewer="other"), dict(approval(), expires_ms=1),
                   dict(approval(), revision="b" * 40), dict(approval(), decision="PENDING")):
            self.assertEqual(evaluate(PUBLIC, PROVIDER, LOCATION, PURPOSE, BASE, 2, ap,
                                      self.fail_reader)["status"], "BLOCKED")
        r = evaluate(PUBLIC, PROVIDER, LOCATION, PURPOSE, BASE, 2, approval(), lambda *_: DATA + b"x")
        self.assertEqual(r["reason"], "ARTIFACT_DIGEST_MISMATCH")

    def test_cli_with_exact_git_object_and_restricted_case(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)

            def git(*args):
                return subprocess.check_output(["git", "-C", work, *args], stderr=subprocess.DEVNULL)

            git("init", "--quiet")
            path = root / PUBLIC
            path.parent.mkdir(parents=True)
            path.write_bytes(DATA)
            (root / RESTRICTED).write_text("synthetic: restricted fixture only")
            git("add", "--", PUBLIC, RESTRICTED)
            git("-c", "user.email=fixture@example.invalid", "-c", "user.name=Fixture",
                "commit", "-qm", "synthetic input fixtures")
            rev = git("rev-parse", "HEAD").decode().strip()
            review = root / "not-tracked-approval.json"
            review.write_text(json.dumps(approval(rev)))
            path.write_text("uncommitted tree must not replace exact blob")
            base = [sys.executable, str(TOOL), "--repo", work, "--provider", PROVIDER,
                    "--location", LOCATION, "--purpose", PURPOSE, "--revision", rev, "--now-ms", "2"]
            valid = subprocess.run([*base, "--path", PUBLIC, "--approval", str(review)],
                                   check=True, capture_output=True, text=True)
            self.assertEqual(json.loads(valid.stdout)["status"], "PERMITTED_DRY_RUN_ONLY")
            review.unlink()
            blocked = subprocess.run([*base, "--path", RESTRICTED, "--approval", str(review)],
                                     capture_output=True, text=True)
            self.assertEqual(blocked.returncode, 3)
            self.assertEqual(json.loads(blocked.stdout)["reason"], "RESTRICTED_DATA")


if __name__ == "__main__":
    unittest.main()
