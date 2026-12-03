# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Check historical thermal C applications against the exact current candidate API."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import shutil
import subprocess
from tempfile import TemporaryDirectory

from lab_recording import SCENARIOS, loads
from reference_lab import verify_oracle

PROFILE = "thermal-c17-static-host-candidate"
API = "include/zarc/control.h"
CLIENT = "examples/thermal/record.c"
SCENARIOS_HEADER = "examples/thermal/reference_scenario.h"
PROVIDER = "src/control.c"
BASELINES = (
    "e0196597e565b416da0e1f643d8afbf89083f3bf",
    "0be9b306f010f7bfd490b80c4ef442573c215110",
)
FLAGS = ("-std=c17", "-O2", "-Wall", "-Wextra", "-Wpedantic", "-Werror")
SYMBOLS = {"zarc_thermal_init", "zarc_thermal_step"}


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def run(*args, cwd=None):
    return subprocess.check_output(args, cwd=cwd, timeout=30)


def git(repo, *args):
    return run("git", "-C", str(repo), *args)


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def file_digest(file):
    with Path(file).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def commands(compiler, source, output, includes):
    return (compiler, *FLAGS, "-I", str(includes), "-c", str(source), "-o", str(output))


def header_gate(original, candidate):
    need(original == candidate, "API_SOURCE_CHANGED_REVIEW_REQUIRED: public header differs")


def symbols(library):
    observed = set()
    for line in run("nm", "-g", "--defined-only", str(library)).decode().splitlines():
        # GNU nm reports archive member labels followed by address/type/name rows.
        fields = line.split()
        if len(fields) == 3:
            need(fields[1] == "T", "unexpected public symbol kind")
            observed.add(fields[2])
    need(observed == SYMBOLS, "public thermal symbols differ")
    return sorted(observed)


def provider(compiler, source, directory, label):
    output = directory / (label + ".o")
    run(*commands(compiler, source / PROVIDER, output, source / "include"))
    archive = directory / (label + ".a")
    run("ar", "rcsD", str(archive), str(output))
    return archive


def capture(exe):
    outputs = {}
    for scenario in SCENARIOS:
        raw = run(str(exe), scenario)
        need(0 < len(raw) <= 16384, "legacy application output size")
        frames = [loads(line) for line in raw.decode("utf-8").splitlines()]
        verify_oracle(frames, scenario)
        outputs[scenario] = {"stdout_sha256": digest(raw), "frames": frames}
    return outputs


def identity(repo, revision, path):
    return git(repo, "rev-parse", revision + ":" + path).decode().strip()


def compare(compiler, repo, rev, phase, candidate_lib, directory):
    # Historical worktree comes from one pinned, trusted repository revision only.
    old = directory / "old"
    git(repo, "worktree", "add", "--quiet", "--detach", str(old), phase)
    try:
        # Even additive edits in the selected public header require explicit review
        # of this narrow profile. An unrelated new public header is not this API.
        old_header = (old / API).read_bytes()
        header_gate(old_header, (repo / API).read_bytes())
        baseline_lib = provider(compiler, old, directory, "baseline-provider")
        declared_symbols = symbols(baseline_lib)
        need(symbols(candidate_lib) == declared_symbols, "exported symbol set changed")

        legacy = directory / "legacy-client.o"
        rebuilt = directory / "rebuilt-client.o"
        run(*commands(compiler, old / CLIENT, legacy, old / "include"))
        run(*commands(compiler, old / CLIENT, rebuilt, repo / "include"))

        reports = {}
        for label, obj, lib in (("original", legacy, baseline_lib),
                                ("legacy_object_relinked", legacy, candidate_lib),
                                ("legacy_source_recompiled", rebuilt, candidate_lib)):
            executable = directory / label
            run(compiler, str(obj), str(lib), "-o", str(executable))
            reports[label] = {"application_object_sha256": file_digest(obj),
                              "provider_archive_sha256": file_digest(lib),
                              "executable_sha256": file_digest(executable),
                              "scenarios": capture(executable)}
        original_result = reports["original"]["scenarios"]
        need(all(report["scenarios"] == original_result for report in reports.values()),
             "historical application results differ after candidate link")
        return {"baseline": phase, "candidate": rev, "public_header_sha256": digest(old_header),
                "legacy_client_blob": identity(repo, phase, CLIENT),
                "legacy_scenario_blob": identity(repo, phase, SCENARIOS_HEADER),
                "historical_provider_blob": identity(repo, phase, PROVIDER),
                "candidate_provider_blob": identity(repo, rev, PROVIDER),
                "public_symbols": declared_symbols, "application_paths": reports,
                "disposition": "MATCHED_CANDIDATE_PROFILE"}
    finally:
        git(repo, "worktree", "remove", "--force", str(old))


def matrix(repo, compiler_name):
    repo = repo.resolve()
    rev = git(repo, "rev-parse", "HEAD").decode().strip()
    need(not git(repo, "status", "--porcelain", "--untracked-files=no"), "tracked checkout is not clean")
    compiler = shutil.which(compiler_name)
    need(compiler is not None, "selected compiler unavailable")
    reports = []
    with TemporaryDirectory(prefix="zarc-api-profile-") as tmp:
        directory = Path(tmp)
        candidate_lib = provider(compiler, repo, directory, "candidate-provider")
        for i, baseline in enumerate(BASELINES):
            git(repo, "merge-base", "--is-ancestor", baseline, rev)
            phase = directory / str(i)
            phase.mkdir()
            reports.append(compare(compiler, repo, rev, baseline, candidate_lib, phase))
    return {"schema": 1, "profile": PROFILE, "source_commit": rev, "machine": platform.machine(),
            "system": platform.system(), "compiler_identity": {
                "executable_sha256": file_digest(compiler),
                "version": run(compiler, "--version").decode().splitlines()[0]},
            "compile_flags": FLAGS, "transitions": reports,
            "release_support": "OPEN", "deprecation_policy_approved": False,
            "acceptance": "OPEN", "qualification_asserted": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", type=Path, default=Path("."))
    parser.add_argument("--compiler", choices=("gcc", "clang"), required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(matrix(args.checkout, args.compiler), indent=2, sort_keys=True))
    except (OSError, ValueError, subprocess.SubprocessError) as err:
        parser.exit(2, f"candidate compatibility check refused: {err}\n")


if __name__ == "__main__":
    main()
