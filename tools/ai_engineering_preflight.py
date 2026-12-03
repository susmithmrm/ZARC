# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Offline synthetic policy exercise; never transmits data or authorizes external use."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

PUBLIC = "fixtures/ai-engineering/public-synthetic.txt"
RESTRICTED = "fixtures/ai-engineering/restricted-synthetic.txt"
POLICY = "ai-engineering-fixture/1"
LIMIT = 4096
MAX_TIME = 2**53 - 1
GIT_ID = re.compile(r"[a-f0-9]{40}\Z")
HASH = re.compile(r"[a-f0-9]{64}\Z")
FIELDS = {"policy", "reviewer", "decision", "provider", "location", "purpose",
          "revision", "path", "sha256", "issued_ms", "expires_ms"}


def denied(reason):
    return {"status": "BLOCKED", "reason": reason, "policy": POLICY,
            "external_use_authorized": False, "data_transmitted": False}


def integer(value, low, high):
    return type(value) is int and low <= value <= high


def matches(pattern, value):
    return type(value) is str and pattern.fullmatch(value) is not None


def object_from_pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("duplicate approval field")
        out[key] = value
    return out


def invalid_constant(value):
    raise ValueError("unsupported approval constant")


def evaluate(path, provider, location, purpose, revision, now_ms, approval, read_blob):
    # Unknown/restricted path and unauthorized destinations are denied before any artifact read.
    if path == RESTRICTED:
        return denied("RESTRICTED_DATA")
    if path != PUBLIC:
        return denied("UNCLASSIFIED_DATA")
    if (provider, location, purpose) != ("fixture-provider", "fixture-eu", "offline-summary-preview"):
        return denied("DESTINATION_OR_PURPOSE_OUT_OF_SCOPE")
    if not matches(GIT_ID, revision) or not integer(now_ms, 0, MAX_TIME):
        return denied("INVALID_CONTEXT")
    if type(approval) is not dict or approval.keys() != FIELDS:
        return denied("APPROVAL_SCHEMA")
    match = {"policy": POLICY, "reviewer": "fixture-reviewer", "decision": "APPROVE_SYNTHETIC",
             "provider": provider, "location": location, "purpose": purpose,
             "revision": revision, "path": path}
    if any(approval[k] != expected for k, expected in match.items()):
        return denied("APPROVAL_SCOPE_OR_REVIEWER")
    if (not integer(approval["issued_ms"], 0, now_ms)
            or not integer(approval["expires_ms"], now_ms, MAX_TIME)
            or approval["expires_ms"] - approval["issued_ms"] > 60000):
        return denied("APPROVAL_TIME")
    if not matches(HASH, approval["sha256"]):
        return denied("APPROVAL_DIGEST")
    try:
        data = read_blob(revision, path)
    except (OSError, ValueError, subprocess.SubprocessError):
        return denied("ARTIFACT_UNAVAILABLE")
    if type(data) is not bytes or not 0 < len(data) <= LIMIT:
        return denied("ARTIFACT_SIZE")
    if hashlib.sha256(data).hexdigest() != approval["sha256"]:
        return denied("ARTIFACT_DIGEST_MISMATCH")
    fields = sorted(FIELDS - {"decision"})
    return {"status": "PERMITTED_DRY_RUN_ONLY", "reason": None,
            "approval_evidence": {k: approval[k] for k in fields},
            "policy": POLICY, "external_use_authorized": False, "data_transmitted": False}


class GitFixture:
    def __init__(self, checkout):
        self.checkout = checkout

    def git(self, *args):
        return subprocess.check_output(
            ["git", "--no-replace-objects", "-C", str(self.checkout), *args], stderr=subprocess.DEVNULL,
            timeout=10,
        )

    def read_blob(self, revision, path):
        if not matches(GIT_ID, revision) or path != PUBLIC:
            raise ValueError("not a supported Git fixture reference")
        if self.git("cat-file", "-t", revision) != b"commit\n":
            raise ValueError("revision is not a commit")
        entries = self.git("ls-tree", "-z", revision, "--", path).split(b"\0")
        if len(entries) != 2 or not entries[0] or entries[1]:
            raise ValueError("expected one tracked fixture")
        header, name = entries[0].split(b"\t", 1)
        mode, kind, object_id = header.split()
        if mode not in {b"100644", b"100755"} or kind != b"blob" or name.decode("utf-8") != path:
            raise ValueError("expected a regular fixture blob")
        size = int(self.git("cat-file", "-s", object_id.decode("ascii")))
        if not 0 < size <= LIMIT:
            raise ValueError("fixture exceeds byte limit")
        return self.git("cat-file", "blob", object_id.decode("ascii"))


def read_approval(path):
    with path.open("rb") as stream:
        raw = stream.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError("approval exceeds byte limit")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=object_from_pairs,
                      parse_constant=invalid_constant)


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--repo", type=Path, default=Path("."))
    cli.add_argument("--path", required=True)
    cli.add_argument("--revision", required=True)
    cli.add_argument("--provider", required=True)
    cli.add_argument("--location", required=True)
    cli.add_argument("--purpose", required=True)
    cli.add_argument("--now-ms", type=int, required=True)
    cli.add_argument("--approval", type=Path)
    args = cli.parse_args(argv)
    approval = None
    if args.approval is not None and args.path == PUBLIC:
        try:
            approval = read_approval(args.approval)
        except (OSError, ValueError, RecursionError):
            print(json.dumps(denied("APPROVAL_UNREADABLE"), sort_keys=True))
            return 3
    verdict = evaluate(args.path, args.provider, args.location, args.purpose, args.revision,
                       args.now_ms, approval, GitFixture(args.repo).read_blob)
    print(json.dumps(verdict, sort_keys=True))
    return 0 if verdict["status"] == "PERMITTED_DRY_RUN_ONLY" else 3


if __name__ == "__main__":
    sys.exit(main())
