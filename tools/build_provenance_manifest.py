# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Bind a pair of existing Zephyr build-only bundles to the exact source checkout."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

BOARDS = ("frdm_k64f", "nucleo_f446re")
COMMIT = re.compile(r"[0-9a-f]{40}")
CHECKSUM = re.compile(r"([0-9a-f]{64}) [ *]([.a-zA-Z0-9_-]+)")
SAFE_NAME = re.compile(r"\.?[a-zA-Z0-9][a-zA-Z0-9_.-]*")
REQUIRED = {".config", "board.txt", "compiler.txt", "CMakeCache.txt", "zephyr.dts", "zephyr.elf",
            "zephyr.map", "zarc-commit.txt", "zephyr-commit.txt", "zephyr-frozen.yml",
            "common-source-blobs.txt", "zephyr-sdk-sha256.sum", "python-dependencies.txt",
            "disposition.txt", "native-facts.json", "native-memory-evidence.json"}
SOURCE_ROOTS = ("src", "include", "examples/thermal", "ports/zephyr/replay")
SHARED_PATHS = ("src/control.c", "include/zarc/control.h",
                "examples/thermal/reference_scenario.h", "ports/zephyr/replay/main.c")
SDK_ARCHIVE = "zephyr-sdk-0.17.2_linux-x86_64_minimal.tar.xz"
MAX_ARTIFACT = 64 * 1024 * 1024


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def unique(items):
    result = {}
    for key, value in items:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def text(path, limit=1024 * 1024):
    need(path.is_file() and not path.is_symlink(), "expected plain artifact")
    with path.open("rb") as stream:
        raw = stream.read(limit + 1)
    need(0 < len(raw) <= limit, "artifact text bounds")
    return raw.decode("utf-8")


def content_digests(root):
    root = Path(root)
    need(root.is_dir() and not root.is_symlink(), "expected plain build bundle directory")
    entries = {}
    for line in text(root / "SHA256SUMS", 32768).splitlines():
        match = CHECKSUM.fullmatch(line)
        need(match is not None, "malformed artifact checksum")
        sha, name = match.groups()
        need(SAFE_NAME.fullmatch(name) is not None and name != "SHA256SUMS" and name not in entries,
             "unsupported or duplicate artifact path")
        entries[name] = sha
    need(REQUIRED <= entries.keys() and len(entries) <= 64, "build bundle evidence inventory")
    need({p.name for p in root.iterdir()} == set(entries) | {"SHA256SUMS"}, "checksum coverage mismatch")
    for name, expected in entries.items():
        path = root / name
        need(path.is_file() and not path.is_symlink() and path.stat().st_size <= MAX_ARTIFACT,
             "artifact file type or size")
        sha = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                sha.update(chunk)
        need(sha.hexdigest() == expected, "artifact digest mismatch: " + name)
    return entries


def checkout_identity(repo, expected):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(repo), *args], text=True, timeout=15)
    need(type(expected) is str and COMMIT.fullmatch(expected) is not None and
         git("rev-parse", "HEAD").strip() == expected, "exact checkout revision")
    need(not git("status", "--porcelain", "--untracked-files=no", "--", *SOURCE_ROOTS).strip(),
         "tracked source checkout is not clean")
    subtrees = {}
    for leaf in SOURCE_ROOTS:
        sha = git("rev-parse", expected + ":" + leaf).strip()
        need(COMMIT.fullmatch(sha) is not None and git("cat-file", "-t", sha).strip() == "tree",
             "tracked application tree missing")
        subtrees[leaf] = sha
    entries = git("ls-tree", "-r", expected, "--", *SHARED_PATHS)
    blobs = {}
    for line in entries.splitlines():
        prefix, path = line.split("\t", 1)
        mode, kind, sha = prefix.split()
        need(kind == "blob" and mode in ("100644", "100755") and COMMIT.fullmatch(sha) is not None,
             "tracked source blob")
        blobs[path] = (mode, sha)
    need(blobs.keys() == set(SHARED_PATHS), "selected tracked source coverage")
    return subtrees, blobs


def json_report(path):
    report = json.loads(text(path), object_pairs_hook=unique)
    need(type(report) is dict and type(report.get("schema")) is int and report["schema"] == 1,
         "unexpected artifact report schema")
    return report


def manifest(root, board, expected, source):
    artifacts = content_digests(root)
    read = lambda name: text(root / name)
    need(read("board.txt").strip() == board and read("zarc-commit.txt").strip() == expected and
         read("disposition.txt").strip() == "BUILD_ONLY; PHYSICAL_EXECUTION_NOT_RUN; NO_QUALIFICATION",
         "build board, checkout or scope")
    upstream = read("zephyr-commit.txt").strip()
    need(COMMIT.fullmatch(upstream) is not None, "invalid upstream revision")
    subtrees, expected_blobs = source
    observed_blobs = {}
    for line in read("common-source-blobs.txt").splitlines():
        prefix, path = line.split("\t", 1)
        mode, sha, stage = prefix.split()
        need(path not in observed_blobs and stage == "0", "duplicate or unmerged source blob")
        observed_blobs[path] = (mode, sha)
    need(observed_blobs == expected_blobs, "build sources do not match checkout")

    for name in ("native-facts.json", "native-memory-evidence.json"):
        report = json_report(root / name)
        need((report.get("board"), report.get("source_commit"), report.get("zephyr_commit"),
              report.get("physical_execution"), report.get("qualification_asserted")) ==
             (board, expected, upstream, "NOT RUN", False) and
             report.get("qualification_asserted") is False,
             "board report identity or scope")
        reported = report.get("artifact_sha256")
        need(type(reported) is dict and {".config", "zephyr.dts", "zephyr.elf", "zephyr.map"} <= reported.keys() and
             all(artifacts.get(name) == sha and sha is not None for name, sha in reported.items()),
             "board reports refer to different build artifacts")
    sdk = [match.group(1) for line in read("zephyr-sdk-sha256.sum").splitlines()
           if (match := CHECKSUM.fullmatch(line)) and match.group(2) == SDK_ARCHIVE]
    need(len(sdk) == 1, "selected SDK archive identity absent or repeated")
    compiler = read("compiler.txt").splitlines()[0].strip()
    need(compiler and len(compiler) <= 512, "compiler version absent or oversized")
    return {"schema": 1, "board": board, "build_scope": "BUILD_ONLY",
            "source": {"commit": expected, "git_trees": subtrees,
                       "selected_source_blobs": {k: v[1] for k, v in expected_blobs.items()},
                       "zephyr_commit": upstream, "zephyr_manifest_sha256": artifacts["zephyr-frozen.yml"]},
            "toolchain": {"compiler_version_line": compiler, "compiler_report_sha256": artifacts["compiler.txt"],
                          "sdk_archive": SDK_ARCHIVE, "sdk_archive_sha256": sdk[0],
                          "python_inventory_sha256": artifacts["python-dependencies.txt"]},
            "resolved_configuration": {k: artifacts[k] for k in (".config", "zephyr.dts", "CMakeCache.txt", "zephyr.map")},
            "image": {"kind": "ELF_BUILD_OUTPUT", "sha256": artifacts["zephyr.elf"]},
            "evidence_sha256": artifacts, "physical_execution": "NOT RUN", "release_admission": "OPEN",
            "qualification_asserted": False}


def bundle(repo, expected, root):
    root = Path(root)
    need(root.is_dir() and not root.is_symlink() and
         {p.name for p in root.iterdir()} == {"build-only-" + board for board in BOARDS}, "two board inventory")
    source = checkout_identity(repo, expected)
    bodies = [manifest(root / ("build-only-" + board), board, expected, source) for board in BOARDS]
    first, second = bodies
    need(first["source"] == second["source"] and
         first["toolchain"]["sdk_archive_sha256"] == second["toolchain"]["sdk_archive_sha256"] and
         first["toolchain"]["compiler_report_sha256"] == second["toolchain"]["compiler_report_sha256"] and
         first["image"]["sha256"] != second["image"]["sha256"], "expected common inputs and distinct images")
    return {"schema": 1, "source_commit": expected, "scope": "BUILD_ONLY",
            "variants": [{"manifest_sha256": digest(canonical(body)), "manifest": body} for body in bodies],
            "physical_execution": "NOT RUN", "release_admission": "OPEN"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", type=Path, default=Path("."))
    parser.add_argument("--commit", required=True)
    parser.add_argument("board_bundles", type=Path)
    args = parser.parse_args()
    try:
        result = bundle(args.checkout, args.commit, args.board_bundles)
    except (OSError, ValueError, subprocess.SubprocessError) as err:
        parser.exit(2, f"manifest refused: {err}\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
