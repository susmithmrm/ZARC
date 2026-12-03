# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Observe exact installed file identities in an offline service fixture."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from lab_recording import loads, require
from reference_lab import verify_oracle

PREVIOUS = "e0196597e565b416da0e1f643d8afbf89083f3bf"
FILES = {"controller": "controller.txt", "configuration": "scenario.txt", "image": "thermal-recorder"}


def run(*args, cwd=None):
    return subprocess.check_output(args, cwd=cwd, timeout=30)


def git(repo, *args):
    return run("git", "-C", str(repo), *args).decode().strip()


def fingerprint(raw):
    return hashlib.sha256(raw).hexdigest()


def read(root, name):
    path = root / name
    if not path.exists() and not path.is_symlink():
        return None
    require(path.is_file() and not path.is_symlink(), "invalid service fixture file")
    with path.open("rb") as stream:
        raw = stream.read(8 * 1024 * 1024 + 1)
    require(0 < len(raw) <= 8 * 1024 * 1024, "fixture file size")
    return raw


def reconcile(intent, actual, resolved):
    require(set(intent) == set(actual) == set(FILES), "service inventory fields")
    comparators = {key: ("MISSING" if actual[key] is None else
                         "MATCH" if actual[key] == intent[key] else "MISMATCH")
                   for key in FILES}
    build = resolved.get(actual["image"])
    # The source version is lookup-derived from a known installed image, never read
    # from the desired deployment or inferred if the image is unknown.
    outcome = "MATCHED_FIXTURE" if build and all(v == "MATCH" for v in comparators.values()) else "UNRESOLVED"
    return {"disposition": outcome, "field_results": comparators, "declared": intent,
            "observed": actual, "resolved_observed_component": build,
            "observed_model": {"selected": False, "fingerprint": None},
            "controller_authentication": "NOT RUN",
            "deployment_authorization": "FIXTURE_DECLARATION_ONLY"}


def build(repo, image):
    command = ("cc", "-std=c17", "-O2", "-Iinclude", "src/control.c", "examples/thermal/record.c")
    revision = git(repo, "rev-parse", "HEAD")
    # Equivalent code can produce byte-identical optimized images. A fixture-only
    # ELF note ties the actual binary to its exact checkout without changing replay logic.
    run(*command, "-Wl,--build-id=0x" + revision, "-o", str(image), cwd=repo)
    notes = run("readelf", "-n", str(image)).decode().splitlines()
    ids = [line.split(":", 1)[1].strip() for line in notes if line.strip().startswith("Build ID:")]
    require(ids == [revision], "fixture ELF does not contain its exact source revision")
    raw = read(image.parent, image.name)
    return fingerprint(raw), {"source_commit": revision, "elf_fixture_build_id": ids[0],
                              "controller_blob": git(repo, "rev-parse", revision + ":src/control.c"),
                              "application_blob": git(repo, "rev-parse", revision + ":examples/thermal/record.c")}


def observation(installed):
    actual = {}
    for kind, name in FILES.items():
        raw = read(installed, name)
        actual[kind] = None if raw is None else fingerprint(raw)
    return actual


def fixture(repo):
    rev = git(repo, "rev-parse", "HEAD")
    require(not git(repo, "status", "--porcelain", "--untracked-files=no"), "tracked checkout is not clean")
    git(repo, "merge-base", "--is-ancestor", PREVIOUS, rev)
    with TemporaryDirectory(prefix="zarc-inventory-") as tmp:
        tmp = Path(tmp)
        old = tmp / "previous"
        git(repo, "worktree", "add", "--quiet", "--detach", str(old), PREVIOUS)
        try:
            old_image = tmp / "prior-image"
            new_image = tmp / "new-image"
            old_hash, old_source = build(old, old_image)
            new_hash, new_source = build(repo, new_image)
            require(old_hash != new_hash, "fixture requires distinct built images")
            resolved = {old_hash: old_source, new_hash: new_source}
            installed = tmp / "installed"
            installed.mkdir()
            control_bytes = b"host-recorder-inventory-fixture\n"
            (installed / FILES["controller"]).write_bytes(control_bytes)
            stages = []

            def stage(name, desired_image, desired_config, *, replay=False):
                intent = {"controller": fingerprint(control_bytes), "image": desired_image,
                          "configuration": fingerprint(desired_config)}
                obs = observation(installed)
                result = reconcile(intent, obs, resolved)
                result["step"] = name
                if replay:
                    require(result["disposition"] == "MATCHED_FIXTURE", "fixture replay identity")
                    scenario = read(installed, FILES["configuration"]).decode().strip()
                    require(scenario in ("nominal", "stale"), "fixture scenario")
                    raw = run(str(installed / FILES["image"]), scenario)
                    require(0 < len(raw) <= 16384, "fixture output size")
                    frames = [loads(line) for line in raw.decode().splitlines()]
                    verify_oracle(frames, scenario)
                    require(obs == observation(installed), "installed files changed during replay")
                    result["actual_replay"] = {"scenario_from_installed_configuration": scenario,
                                               "stdout_sha256": fingerprint(raw)}
                stages.append(result)
                return result

            shutil.copy2(old_image, installed / FILES["image"])
            (installed / FILES["configuration"]).write_bytes(b"nominal\n")
            before = stage("before", old_hash, b"nominal\n", replay=True)
            stale = stage("desired_upgrade_is_not_observed", new_hash, b"stale\n")
            require(stale["resolved_observed_component"] == old_source and
                    stale["field_results"]["image"] == "MISMATCH", "stale desired identity not detected")
            shutil.copy2(new_image, installed / FILES["image"])
            (installed / FILES["configuration"]).unlink()
            gap = stage("configuration_missing", new_hash, b"stale\n")
            require(gap["field_results"]["configuration"] == "MISSING" and
                    gap["observed"]["configuration"] is None, "missing configuration not detected")
            (installed / FILES["configuration"]).write_bytes(b"stale\n")
            stage("after", new_hash, b"stale\n", replay=True)
            require(before["observed"]["image"] != stages[-1]["observed"]["image"], "exact image did not change")
        finally:
            git(repo, "worktree", "remove", "--force", str(old))
    return {"schema": 1, "source_commit": rev, "scope": "DISPOSABLE_OFFLINE_HOST_FIXTURE",
            "resolved_build_records": resolved, "stages": stages, "physical_manufacture": "NOT RUN",
            "physical_service": "NOT RUN", "release_inventory_approval": "OPEN"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", type=Path, default=Path("."))
    args = parser.parse_args()
    print(json.dumps(fixture(args.checkout.resolve()), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
