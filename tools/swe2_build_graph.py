# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Capture native build relationships from Ninja, ar and generated inputs.

Off-target engineering evidence only. No compiler command from the database is
executed. Native build targets are queried with fixed tool arguments.
"""
import argparse
import json
import subprocess
from collections import Counter
from pathlib import Path

from swe2_native_evidence import indexed, inspect, read_settings, require, safe_path
from target_manifest import generate
from wp01_graph import canonical, digest, load_json

ROOT = Path(__file__).resolve().parents[1]
PROFILES = ("companion", "edge", "zonal", "integrated")
SOURCE_SUFFIXES = {".c", ".cc", ".cpp", ".cxx", ".S", ".s"}
PROJECT_ROOTS = ("src/", "platform/zephyr/")
APP_TARGET = "app/libapp.a"
ELF_TARGET = "zephyr/zephyr.elf"


def run(directory, *command):
    return subprocess.check_output(command, cwd=directory, text=True)


def classify(db, build_dir, root, zephyr_root):
    require(isinstance(db, list), "invalid Ninja compilation database")
    result = {"project": [], "generated": [], "zephyr": [], "other": []}
    seen = set()
    for row in db:
        require(isinstance(row, dict), "invalid compilation record")
        file = row.get("file")
        out = row.get("output")
        if not isinstance(file, str) or Path(file).suffix not in SOURCE_SUFFIXES:
            continue
        require(isinstance(out, str) and out, "compile output not recorded")
        directory = Path(row.get("directory", str(build_dir))).resolve()
        src = (directory / file).resolve()
        obj = (directory / out).resolve()
        key = (src, obj)
        if key in seen:
            continue
        seen.add(key)
        require(obj.is_relative_to(build_dir.resolve()), "compile output outside build")
        if src.is_relative_to(build_dir.resolve()):
            category, name = "generated", src.relative_to(build_dir.resolve()).as_posix()
        elif src.is_relative_to(root.resolve()):
            category, name = "project", src.relative_to(root.resolve()).as_posix()
        elif src.is_relative_to(zephyr_root.resolve()):
            category, name = "zephyr", src.relative_to(zephyr_root.resolve()).as_posix()
        else:
            category, name = "other", src.name
        result[category].append({"source": name,
                                 "object": obj.relative_to(build_dir.resolve()).as_posix()})
    for rows in result.values():
        rows.sort(key=lambda row: (row["source"], row["object"]))
    return result


def match_archive(project, members):
    """Match object basename only when unique in both relevant inventories."""
    project_counts = Counter(Path(row["object"]).name for row in project)
    member_counts = Counter(Path(name).name for name in members)
    rows = []
    for row in project:
        basename = Path(row["object"]).name
        status = ("ARCHIVE_MEMBER_MATCH" if project_counts[basename] == member_counts[basename] == 1
                  else "AMBIGUOUS" if member_counts[basename] else "NOT_IDENTIFIED")
        rows.append({**row, "archive_member": basename if status == "ARCHIVE_MEMBER_MATCH" else None,
                     "status": status})
    matched = {row["archive_member"] for row in rows if row["archive_member"] is not None}
    return rows, sorted(name for name in members if Path(name).name not in matched)


def graph_for(root, build_dir, zephyr_root, profile, source, artifacts):
    require((build_dir / "build.ninja").is_file(), "missing Ninja build graph")
    manifest = load_json(root / f"config/targets/native-sim-{profile}.json")
    header = build_dir / "generated/zarc_manifest.h"
    require(header.is_file(), "generated manifest missing")
    expected = generate(manifest).encode("utf-8")
    require(header.read_bytes() == expected, "actual generated manifest mismatch")
    raw = json.loads(run(build_dir, "ninja", "-t", "compdb"))
    compilation = classify(raw, build_dir, root, zephyr_root)
    project = [r for r in compilation["project"] if r["source"].startswith(PROJECT_ROOTS)]
    require(bool(project), "no project compile units identified")
    for row in project:
        name = row["source"]
        require(name in source and inspect(root, source[name]) == "HASH_MATCH",
                "project compilation source not reconciled: " + name)
    members = run(build_dir, "ar", "t", APP_TARGET).splitlines()
    require(bool(members), "application archive empty")
    app, unmatched = match_archive(project, members)
    elf_name = (build_dir / ELF_TARGET).relative_to(root).as_posix()
    require(elf_name in artifacts and inspect(root, artifacts[elf_name]) == "HASH_MATCH",
            "actual ELF provenance mismatch")
    ipc = [r["source"] for r in app if r["source"] in {
        "platform/zephyr/adapters/ipc.c", "platform/zephyr/runtime/src/ipc_fixture.c"}]
    # Build membership is not identical to linked code/data reachability.
    return {"profile": profile, "generated_manifest_sha256": digest(expected),
            "manifest_header": "BYTE_IDENTICAL",
            "elf_sha256": artifacts[elf_name]["sha256"],
            "project_compilation_to_archive": app, "unmatched_archive_members": unmatched,
            "compile_counts": {k: len(v) for k, v in compilation.items()},
            "zephyr_compilation_units": compilation["zephyr"],
            "generated_compilation_units": compilation["generated"],
            "other_compilation_units": compilation["other"],
            "ipc_compile_units": ipc,
            "app_target_dependencies": run(build_dir, "ninja", "-t", "query", APP_TARGET),
            "elf_target_dependencies": run(build_dir, "ninja", "-t", "query", ELF_TARGET),
            "runtime_component_graph": "UNRESOLVED_NOT_ADMITTED"}


def capture(root, build_root, zephyr_root, expected_commit):
    root = root.resolve()
    build_root = build_root.resolve()
    require(build_root.is_relative_to(root), "build outside checkout")
    require(zephyr_root.is_dir(), "Zephyr source unavailable")
    evidence = load_json(root / "native-build-evidence.json")
    require(evidence["commit"] == expected_commit and evidence["tracked_source_clean"] is True,
            "incorrect native build provenance")
    source, artifacts = indexed(evidence["source"]), indexed(evidence["build_artifacts"])
    result = []
    for profile in PROFILES:
        configs = []
        for cfg in build_root.rglob(".config"):
            if read_settings(cfg.read_text(encoding="utf-8")).get(
                    "CONFIG_ZARC_REFERENCE_PROFILE") == '"' + profile + '"':
                configs.append(cfg)
        require(len(configs) == 1, "ambiguous generated profile: " + profile)
        config_name = configs[0].relative_to(root).as_posix()
        require(config_name in artifacts and inspect(root, artifacts[config_name]) == "HASH_MATCH",
                "Kconfig provenance mismatch")
        result.append(graph_for(root, configs[0].parent.parent, zephyr_root,
                                profile, source, artifacts))
    return {"status": "RESOLVED_NATIVE_BUILD_RELATIONSHIPS_NOT_ADMITTED",
            "commit": expected_commit, "profiles": result,
            "limitations": ["Compilation and archive relationships are not a complete runtime component graph.",
                            "Archive membership is not proof of final binary reachability.",
                            "Native simulation is not physical hardware, ownership or isolation proof.",
                            "No accepted scope, allocation or architecture gate verdict."]}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--build", required=True, type=Path)
    p.add_argument("--zephyr", required=True, type=Path)
    p.add_argument("--expected-commit", required=True)
    p.add_argument("--out", required=True, type=Path)
    a = p.parse_args()
    try:
        result = capture(ROOT, a.build, a.zephyr, a.expected_commit)
        a.out.write_bytes(canonical(result))
        print(json.dumps({"status": result["status"], "commit": result["commit"],
                          "profiles": [{"profile": x["profile"], "compile_counts": x["compile_counts"],
                                        "header": x["manifest_header"],
                                        "matched_archive_members": sum(y["status"] == "ARCHIVE_MEMBER_MATCH"
                                                                       for y in x["project_compilation_to_archive"]),
                                        "unmatched_archive_members": x["unmatched_archive_members"],
                                        "ipc_compile_units": x["ipc_compile_units"]}
                                       for x in result["profiles"]]}, sort_keys=True))
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as error:
        p.exit(1, "Rejected: " + str(error) + "\n")


if __name__ == "__main__":
    main()
