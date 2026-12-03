# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Inspect actual GCC dependency rows retained by an existing Zephyr Ninja build."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shlex
import subprocess

SUBJECTS = {
    "src/control.c": {"include/zarc/control.h"},
    "src/observation_codec.c": {"include/zarc/observation_codec.h", "include/zarc/control.h"},
}
BOARDS = {"nucleo_f446re", "frdm_k64f"}
GCC = "arm-zephyr-eabi/bin/arm-zephyr-eabi-gcc"
GENERATED = "zephyr/include/generated/zephyr/autoconf.h"
ZEPHYR_WRAPPER = "include/zephyr/toolchain/zephyr_stdint.h"
STANDARD = {"stddef.h", "stdbool.h", "stdint.h", "limits.h", "syslimits.h"}


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, data):
    path.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def object_for(rows, build, source, compiler):
    hits = []
    for row in rows:
        directory = Path(row["directory"]).resolve()
        if (directory / row["file"]).resolve() != source:
            continue
        need(directory == build, "unexpected compiler working directory")
        args = row.get("arguments") or shlex.split(row["command"])
        need(Path(args[0]).resolve() == compiler.resolve(), "unexpected compiler for portable source")
        need(args.count("-o") == 1, "compiler output option must be explicit")
        obj = Path(args[args.index("-o") + 1])
        need(not obj.is_absolute() and ".." not in obj.parts and obj.suffix in (".o", ".obj"),
             "unexpected Ninja object location")
        need((build / obj).is_file() and (build / obj).resolve().is_relative_to(build),
             "compiler object is absent or outside build")
        hits.append((obj.as_posix(), args))
    need(len(hits) == 1, f"exactly one compile row required: {source.name}")
    return hits[0]


def ninja_paths(output, object_name):
    lines = output.splitlines()
    need(bool(lines), "missing Ninja dependency report")
    match = re.fullmatch(re.escape(object_name) + r": #deps ([0-9]+), deps mtime [0-9]+ \(VALID\)", lines[0])
    need(match is not None, "missing or stale Ninja dependency record")
    paths = [line[4:] for line in lines[1:] if line.strip()]
    need(all(line.startswith("    ") and line[4:].strip() == line[4:] for line in lines[1:] if line.strip())
         and len(paths) == len(set(paths)) == int(match[1]) and 0 < len(paths) <= 128,
         "unexpected Ninja dependency row count or shape")
    return paths


def standard_toolchain(rel):
    # Zephyr SDK 0.17.2 installs its generic target C library here, outside the board HAL tree.
    return (re.fullmatch(r"arm-zephyr-eabi/lib/gcc/arm-zephyr-eabi/[^/]+/include(?:-fixed)?/.+", rel)
            or rel.startswith("arm-zephyr-eabi/picolibc/include/")
            or rel.startswith("arm-zephyr-eabi/arm-zephyr-eabi/include/")
            or rel.startswith("arm-zephyr-eabi/arm-zephyr-eabi/picolibc/include/"))


def closure(paths, subject, repo, build, zephyr, sdk):
    project, infrastructure = {}, {}
    allowed = SUBJECTS[subject] | {subject}
    for path in paths:
        resolved = (build / path).resolve()
        need(resolved.is_file(), f"dependency file missing: {path}")
        if resolved.is_relative_to(repo):
            rel = resolved.relative_to(repo).as_posix()
            need(rel in allowed, f"unapproved generic project dependency: {rel}")
            project[rel] = digest(resolved)
        elif resolved.is_relative_to(build):
            rel = resolved.relative_to(build).as_posix()
            need(rel == GENERATED, f"unapproved generated dependency: {rel}")
            infrastructure["build:" + rel] = digest(resolved)
        elif resolved.is_relative_to(zephyr):
            rel = resolved.relative_to(zephyr).as_posix()
            permitted = rel == ZEPHYR_WRAPPER or (
                rel.startswith("lib/libc/minimal/include/") and Path(rel).name in STANDARD)
            need(permitted, f"unapproved Zephyr dependency: {rel}")
            infrastructure["zephyr:" + rel] = digest(resolved)
        elif resolved.is_relative_to(sdk):
            rel = resolved.relative_to(sdk).as_posix()
            need(standard_toolchain(rel), f"unapproved SDK dependency: {rel}")
            infrastructure["sdk:" + rel] = digest(resolved)
        else:
            raise ValueError(f"unapproved external dependency: {path}")
    need(set(project) == allowed, f"{subject}: expected project closure was not reported")
    need("build:" + GENERATED in infrastructure, "missing effective Zephyr configuration header")
    return {"project_sha256": project, "infrastructure_sha256": infrastructure}


def capture(board, repo, build, zephyr, sdk, evidence):
    repo, build, zephyr, sdk, evidence = [Path(p).resolve() for p in (repo, build, zephyr, sdk, evidence)]
    need(board in BOARDS and (evidence / "board.txt").read_text().strip() == board, "build board identity")
    need(not any(a == b or a.is_relative_to(b) for a in (repo, build, zephyr, sdk)
                 for b in (repo, build, zephyr, sdk) if a != b), "nested build roots are not supported")
    db = build / "compile_commands.json"
    need(0 < db.stat().st_size <= 16 * 1024 * 1024, "compile database bounds")
    rows = json.loads(db.read_text(encoding="utf-8"))
    report = {"schema": 1, "board": board, "source_commit": (evidence / "zarc-commit.txt").read_text().strip(),
              "zephyr_commit": (evidence / "zephyr-commit.txt").read_text().strip(),
              "manifest_sha256": digest(evidence / "zephyr-frozen.yml"),
              "compile_database_sha256": digest(db), "physical_execution": "NOT RUN", "subjects": {}}
    for index, subject in enumerate(SUBJECTS):
        obj, args = object_for(rows, build, (repo / subject).resolve(), sdk / GCC)
        result = subprocess.run(["ninja", "-t", "deps", obj], cwd=build,
                                check=True, capture_output=True, text=True, timeout=15)
        raw = evidence / f"portable-deps-{index}.txt"
        raw.write_text(result.stdout, encoding="utf-8")
        values = closure(ninja_paths(result.stdout, obj), subject, repo, build, zephyr, sdk)
        report["subjects"][subject] = {**values, "object_relative_path": obj,
                                       "compiler_argv": args, "ninja_output_sha256": digest(raw)}
    return report


def reconcile(roots):
    reports = []
    for root in roots:
        data = json.loads((root / "portable-dependency-gate.json").read_text(encoding="utf-8"))
        need(data["physical_execution"] == "NOT RUN" and data["schema"] == 1
             and data["board"] == (root / "board.txt").read_text().strip()
             and data["source_commit"] == (root / "zarc-commit.txt").read_text().strip()
             and data["zephyr_commit"] == (root / "zephyr-commit.txt").read_text().strip()
             and data["manifest_sha256"] == digest(root / "zephyr-frozen.yml")
             and data["subjects"].keys() == SUBJECTS.keys(), "dependency evidence identity")
        for index, subject in enumerate(SUBJECTS):
            need(data["subjects"][subject]["ninja_output_sha256"] == digest(root / f"portable-deps-{index}.txt"),
                 "dependency output checksum")
        reports.append(data)
    need(len(reports) == 2 and {r["board"] for r in reports} == BOARDS, "two distinct board gates required")
    a, b = reports
    for field in ("source_commit", "zephyr_commit", "manifest_sha256"):
        need(a[field] == b[field], "board gates do not use identical sources")
    for subject in SUBJECTS:
        left, right = [row["subjects"][subject] for row in reports]
        need(left["project_sha256"] == right["project_sha256"], f"{subject}: project dependency mismatch")
        infra = [{k: v for k, v in side["infrastructure_sha256"].items() if k != "build:" + GENERATED}
                 for side in (left, right)]
        need(infra[0] == infra[1], f"{subject}: toolchain or upstream infrastructure mismatch")
    return {"schema": 1, "source_commit": a["source_commit"], "boards": sorted(BOARDS),
            "subjects": sorted(SUBJECTS), "result": "SELECTED_GENERIC_DEPENDENCIES_MATCH",
            "physical_execution": "NOT RUN", "provider_substitution": "OPEN", "approval": "OPEN"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    board = modes.add_parser("capture")
    board.add_argument("board", choices=sorted(BOARDS))
    for arg in ("repo", "build", "zephyr", "sdk", "evidence"):
        board.add_argument(arg, type=Path)
    both = modes.add_parser("reconcile")
    both.add_argument("first", type=Path)
    both.add_argument("second", type=Path)
    both.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.mode == "capture":
        result = capture(args.board, args.repo, args.build, args.zephyr, args.sdk, args.evidence)
        write(args.evidence / "portable-dependency-gate.json", result)
    else:
        write(args.output, reconcile([args.first, args.second]))


if __name__ == "__main__":
    main()
