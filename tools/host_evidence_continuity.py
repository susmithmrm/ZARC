# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Preserve, invalidate or flag unknown applicability of one host replay evidence scope."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

from lab_recording import SCENARIOS, PROVIDER, load, loads
from reference_lab import verify_oracle
from scoped_evidence import canonical, manifest, sha, verify

COMMIT = re.compile(r"[a-f0-9]{40}")
SCOPE = "thermal-host-four-scenarios"
METHOD = "cc-c17-standalone-host-v1"
COMPILE = ("-std=c17", "-O0", "-Iinclude", "src/control.c", "examples/thermal/record.c")
TRACK = {"src/control.c", "examples/thermal/record.c", "examples/thermal/reference_scenario.h",
         "tools/reference_lab.py", "tools/lab_recording.py"}
HEADERS = "include/zarc/"
DOCS = "docs/"
ASSUMPTIONS = [
    "Standalone trusted local host replay with fixed four-scenario scope.",
    "Only declared source paths and compiler and interpreter identities are compared.",
    "No release, physical result, independent authority or mandatory-test waiver."
]


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def run(args, cwd=None):
    return subprocess.check_output(args, cwd=cwd, timeout=30)


def git(repo, *args):
    return run(["git", "-C", str(repo), *args])


def fingerprint(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write(path, obj):
    with path.open("xb") as stream:
        stream.write(canonical(obj))


def capture(repo, out):
    """Run only against a trusted, clean checkout whose C and Python are safe to execute."""
    repo, out = Path(repo).resolve(), Path(out).resolve()
    rev = git(repo, "rev-parse", "HEAD").decode().strip()
    need(COMMIT.fullmatch(rev) and not git(repo, "status", "--porcelain"), "exact clean checkout required")
    need(repo not in out.parents and out != repo, "capture output must be outside source checkout")
    compiler = shutil.which("cc")
    need(compiler is not None, "cc required")
    out.mkdir(parents=True, exist_ok=False)
    binary = out / "thermal-host"
    run([compiler, *COMPILE, "-o", str(binary)], repo)
    for scenario in SCENARIOS:
        run([sys.executable, "tools/reference_lab.py", str(binary), scenario,
             str(out / (scenario + ".json"))], repo)
    environment = {"compiler": fingerprint(compiler), "interpreter": fingerprint(sys.executable),
                   "compile_args": list(COMPILE), "binary_sha256": fingerprint(binary)}
    write(out / "environment.json", environment)
    entries = []
    for name in sorted([*(s + ".json" for s in SCENARIOS), "environment.json"]):
        payload = (out / name).read_bytes()
        entries.append({"name": name, "status": "AVAILABLE", "bytes": len(payload), "sha256": sha(payload)})
    blob = canonical(manifest("local-fixture", rev, SCOPE, METHOD, ASSUMPTIONS, entries))
    (out / "manifest.json").write_bytes(blob)
    print(sha(blob))


def bounded(path, limit):
    need(path.is_file() and not path.is_symlink(), "expected plain input file")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    need(0 < len(data) <= limit, "evidence input bound")
    return data


def open_capture(directory, expected_digest):
    root = Path(directory)
    raw = bounded(root / "manifest.json", 65536)
    details = loads(raw.decode("utf-8"))
    report = verify(raw, expected_digest, root, SCOPE)
    need(details["method"] == METHOD and details["assumptions"] == ASSUMPTIONS and
         {e["name"] for e in report["entries"]} ==
         {*(s + ".json" for s in SCENARIOS), "environment.json"} and
         all(e["status"] == "INTEGRITY_MATCH" for e in report["entries"]), "fixture evidence inventory")
    env = loads(bounded(root / "environment.json", 8192).decode("utf-8"))
    keys = ("compiler", "interpreter", "binary_sha256")
    need(type(env) is dict and env.keys() == {*keys, "compile_args"} and
         env["compile_args"] == list(COMPILE) and all(type(env[k]) is str and
         re.fullmatch(r"[a-f0-9]{64}", env[k]) for k in keys), "fixture method environment")
    frames = {}
    for scenario in SCENARIOS:
        rec = load(root / (scenario + ".json"))
        need(rec["source_commit"] == report["revision"] and rec["binary_sha256"] == env["binary_sha256"]
             and rec["scenario"] == scenario and rec["provider"] == PROVIDER, "mixed evidence identity")
        verify_oracle(rec["frames"], scenario)
        frames[scenario] = rec["frames"]
    return report["revision"], env, frames


def classify(paths, same_environment, same_frames):
    changed = sorted(p for p in paths if p in TRACK or p.startswith(HEADERS))
    unknown = sorted(p for p in paths if p not in changed and not p.startswith(DOCS))
    if changed or not same_frames:
        disposition = "INVALIDATED"
    elif unknown or not same_environment:
        disposition = "UNKNOWN_IMPACT"
    else:
        disposition = "PRESERVED_FOR_REVIEW"
    return disposition, changed, unknown


def compare(repo, before, earlier_sha, after, later_sha):
    rev1, env1, frames1 = open_capture(before, earlier_sha)
    rev2, env2, frames2 = open_capture(after, later_sha)
    need(rev1 != rev2, "distinct source revisions required")
    need(subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", rev1, rev2],
                        timeout=15, check=False).returncode == 0, "source revision ancestry unavailable")
    raw_paths = git(repo, "diff", "--no-renames", "--name-only", "-z", rev1, rev2, "--")
    need(len(raw_paths) <= 1024 * 1024, "diff inventory bound")
    paths = {v.decode("utf-8") for v in raw_paths.split(b"\0") if v}
    same_env = all(env1[k] == env2[k] for k in ("compiler", "interpreter", "compile_args"))
    same_frames = frames1 == frames2
    state, changed, unknown = classify(paths, same_env, same_frames)
    return {"schema": 1, "scope": SCOPE, "method": METHOD,
            "original": {"source_commit": rev1, "manifest_sha256": earlier_sha},
            "comparison": {"source_commit": rev2, "manifest_sha256": later_sha},
            "disposition": state, "changed_dependencies": changed, "unclassified_changes": unknown,
            "declared_compiler_and_interpreter_match": same_env, "logical_outputs_equal": same_frames,
            "assumptions": ASSUMPTIONS, "independent_review": "OPEN", "accepted_evidence_reuse": False,
            "required_tests_waived": False, "artifact_origin_authenticated": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    cap = sub.add_parser("capture")
    cap.add_argument("checkout", type=Path)
    cap.add_argument("output", type=Path)
    comp = sub.add_parser("compare")
    comp.add_argument("checkout", type=Path)
    comp.add_argument("before", type=Path)
    comp.add_argument("before_sha256")
    comp.add_argument("after", type=Path)
    comp.add_argument("after_sha256")
    args = parser.parse_args()
    try:
        if args.mode == "capture":
            capture(args.checkout, args.output)
        else:
            report = compare(args.checkout, args.before, args.before_sha256, args.after, args.after_sha256)
            print(json.dumps(report, indent=2, sort_keys=True))
    except (OSError, ValueError, subprocess.SubprocessError) as err:
        parser.exit(2, f"evidence refused: {err}\n")


if __name__ == "__main__":
    main()
