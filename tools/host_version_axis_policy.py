# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Observe distinct release, compatibility and epoch gates for a benign host-only fixture."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from lab_recording import require
from reference_lab import run as replay

TARGET = "thermal-host-fixture"
CURRENT_RELEASE = (1, 4, 0)
COMPATIBILITY = 1
MIN_EPOCH = 4


def command(*args):
    return subprocess.check_output(args, timeout=30, text=True)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def classify(data, actual_image_sha256, *, signature_verified):
    require(type(data) is dict and data.keys() ==
            {"release", "compatibility", "security_epoch", "target", "image_sha256"}, "manifest fields")
    release = data["release"]
    require(type(release) is list and len(release) == 3 and
            all(type(v) is int and 0 <= v <= 65535 for v in release), "release tuple")
    require(all(type(data[k]) is int and 0 <= data[k] <= 65535 for k in ("compatibility", "security_epoch")),
            "invalid compatibility or epoch declaration")
    require(type(data["image_sha256"]) is str and re.fullmatch(r"[a-f0-9]{64}", data["image_sha256"]),
            "image identity declaration")
    if signature_verified is not True:
        return "SIGNATURE_NOT_VERIFIED"
    if data["image_sha256"] != actual_image_sha256:
        return "IMAGE_MISMATCH"
    if data["target"] != TARGET:
        return "TARGET_INCOMPATIBLE"
    if data["compatibility"] != COMPATIBILITY:
        return "INTERFACE_INCOMPATIBLE"
    if data["security_epoch"] < MIN_EPOCH:
        return "EPOCH_FLOOR_REFUSAL"
    if tuple(release) < CURRENT_RELEASE:
        return "RECOVERY_APPROVAL_REQUIRED"
    return "ELIGIBLE_HOST_FIXTURE_REPLAY"


def evaluate(root, actual_image, trusted_public, private, label, declaration, expected):
    manifest = root / (label + ".json")
    sig = root / (label + ".sig")
    blob = json.dumps(declaration, separators=(",", ":"), sort_keys=True).encode()
    manifest.write_bytes(blob)
    command("openssl", "pkeyutl", "-sign", "-rawin", "-inkey", str(private),
            "-in", str(manifest), "-out", str(sig))
    verified = subprocess.run(["openssl", "pkeyutl", "-verify", "-rawin", "-pubin",
                               "-inkey", str(trusted_public), "-in", str(manifest), "-sigfile", str(sig)],
                              timeout=15, capture_output=True, check=False).returncode == 0
    require(verified, "fixture signature could not be verified")
    actual_sha = digest(actual_image)
    outcome = classify(json.loads(blob), actual_sha, signature_verified=verified)
    require(outcome == expected, "wrong local policy disposition")
    result = {"case": label, "manifest": declaration, "manifest_sha256": digest(manifest),
              "signature_sha256": digest(sig), "signature_hex": sig.read_bytes().hex(), "actual_image_sha256": actual_sha,
              "signature_verified_with_ephemeral_fixture_key": verified,
              "disposition": outcome, "actual_replay": "NOT RUN"}
    if outcome == "ELIGIBLE_HOST_FIXTURE_REPLAY":
        report = replay(actual_image, "nominal")
        require(report["binary_sha256"] == actual_sha, "observed replay differs from evaluated file")
        result["actual_replay"] = {"scenario": "nominal", "source_commit": report["source_commit"],
                                   "frames": report["frames"]}
    return result


def main():
    revision = command("git", "rev-parse", "HEAD").strip()
    require(not command("git", "status", "--porcelain", "--untracked-files=no"), "tracked checkout is not clean")
    with TemporaryDirectory(prefix="zarc-version-axis-") as work:
        root = Path(work)
        private, public = root / "test-key.pem", root / "test-public.pem"
        command("openssl", "genpkey", "-algorithm", "ED25519", "-out", str(private))
        command("openssl", "pkey", "-in", str(private), "-pubout", "-out", str(public))
        image = root / "thermal-recorder"
        command("cc", "-std=c17", "-O2", "-Iinclude", "src/control.c", "examples/thermal/record.c",
                "-o", str(image))
        same = {"release": [1, 4, 1], "compatibility": COMPATIBILITY, "security_epoch": MIN_EPOCH,
                "target": TARGET, "image_sha256": digest(image)}
        cases = [
            ("compatible-release", same, "ELIGIBLE_HOST_FIXTURE_REPLAY"),
            ("incompatible-interface", {**same, "compatibility": 2}, "INTERFACE_INCOMPATIBLE"),
            ("incompatible-target", {**same, "target": "other-host-fixture"}, "TARGET_INCOMPATIBLE"),
            ("higher-release-lower-epoch", {**same, "release": [9, 0, 0], "security_epoch": 3},
             "EPOCH_FLOOR_REFUSAL"),
            ("older-release-current-epoch", {**same, "release": [1, 3, 0]}, "RECOVERY_APPROVAL_REQUIRED"),
        ]
        results = [evaluate(root, image, public, private, *case) for case in cases]
        key_sha = digest(public)
        public_key_pem = public.read_text(encoding="ascii")
    print(json.dumps({"schema": 1, "source_commit": revision, "scope": "BENIGN_HOST_FIXTURE_ONLY",
                      "openssl_version": command("openssl", "version").strip(),
                      "ephemeral_public_key_sha256": key_sha, "ephemeral_public_key_pem": public_key_pem, "min_epoch": MIN_EPOCH,
                      "release_at_start": CURRENT_RELEASE, "compatibility": COMPATIBILITY,
                      "cases": results, "recovery_authorization": "OPEN", "activation_or_installation": "NOT RUN",
                      "production_trust_chain": "NOT RUN", "approval": "OPEN"}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
