# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Capture native build relationships from Ninja, ar and generated inputs.

Off-target engineering evidence only. No compiler command from the database is
executed. Native build targets are queried with fixed tool arguments.
"""
import argparse
import subprocess
import tempfile
from collections import Counter
from pathlib import Path

from evidence_io import (atomic_write, checked_output, dumps, load as load_json, loads,
                         read_bytes, read_bytes_confined)
from swe2_native_evidence import (confined_bytes, indexed, inspect, read_settings, require,
                                  safe_path, verified_bytes, verified_snapshot)
from target_manifest import generate
from wp01_graph import canonical, digest, graph as project_graph

ROOT = Path(__file__).resolve().parents[1]
PROFILES = ("companion", "edge", "zonal", "integrated")
SOURCE_SUFFIXES = {".c", ".cc", ".cpp", ".cxx", ".S", ".s"}
PROJECT_ROOTS = ("src/", "platform/zephyr/")
APP_TARGET = "app/libapp.a"
ELF_TARGET = "zephyr/zephyr.elf"


def run(directory, *command):
    return checked_output(command, cwd=directory, text=True)


def classify(db, build_dir, root, zephyr_root):
    require(isinstance(db, list), "invalid Ninja compilation database")
    result = {"project": [], "generated": [], "zephyr": [], "other": []}
    seen = {}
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
        normalized = {**row, "directory": str(directory), "file": str(src), "output": str(obj)}
        if key in seen:
            require(seen[key] == normalized, "conflicting compilation records")
            continue
        seen[key] = normalized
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


def recorded_artifact(root, build_dir, relative, artifacts):
    name = (build_dir / relative).relative_to(root).as_posix()
    require(name in artifacts and inspect(root, artifacts[name]) == "HASH_MATCH",
            "build artifact missing or unverifiable: " + name)
    return name, artifacts[name]


def resolved_inputs(root, build_dir, profile, source, artifacts):
    """Tie declared service graph to actual same-run native configuration inputs."""
    manifest_name = f"config/targets/native-sim-{profile}.json"
    require(manifest_name in source, "manifest not in source provenance")
    manifest = loads(verified_bytes(root, source[manifest_name]))
    identities = {}
    config = None
    for kind in (".config", "zephyr.dts", "zephyr.map", "zephyr.elf"):
        name, record = recorded_artifact(root, build_dir, "zephyr/" + kind, artifacts)
        identities[kind] = {"path": name, "sha256": record["sha256"], "bytes": record["bytes"]}
        if kind == ".config":
            config = verified_bytes(root, record)
    projection = project_graph(manifest, config)
    require(projection["profile"] == profile, "manifest profile mismatch")
    projection["identity_stages"]["configured"] = "SAME_RUN_KCONFIG_FEATURES_MATCH"
    projection["identity_stages"]["built"] = "SAME_RUN_ARTIFACT_IDENTITIES_RECORDED"
    projection["native"]["dts"] = "HASH_RECONCILED_NOT_BINDING_PROOF"
    projection["native"]["build_identity"] = "SAME_RUN_HASH_RECONCILED"
    return {"status": "CONFIGURED_BUILD_INPUTS_RECONCILED_NOT_ADMITTED",
            "manifest_source": {"path": manifest_name, "sha256": source[manifest_name]["sha256"]},
            "native_artifacts": identities, "candidate_projection": projection,
            "unresolved": ["Native devicetree ownership and device binding semantics",
                           "Final linked code/data reachability and disabled-feature exclusion",
                           "Runtime component descriptors, deployment units and interface contracts",
                           "Deployed/observed identity, workload and independent approval"]}


def graph_for(root, build_dir, zephyr_root, profile, source, artifacts):
    root = root.resolve()
    build_dir = build_dir.resolve()
    require(build_dir.is_relative_to(root), "build graph outside checkout")
    graph_name, graph_record = recorded_artifact(root, build_dir, "build.ninja", artifacts)
    manifest = load_json(root / f"config/targets/native-sim-{profile}.json")
    header_name, header_record = recorded_artifact(root, build_dir, "generated/zarc_manifest.h", artifacts)
    expected = generate(manifest).encode("utf-8")
    with tempfile.TemporaryDirectory(prefix="zarc-build-graph-") as temp:
        graph = verified_snapshot(root, graph_record, temp, "build.ninja")
        header_snapshot = verified_snapshot(root, header_record, temp, "zarc_manifest.h")
        require(read_bytes(header_snapshot) == expected, "actual generated manifest mismatch")

        def ninja(*arguments):
            return run(build_dir, "ninja", "-f", str(graph), *arguments)

        raw = loads(ninja("-t", "compdb"))
        compilation = classify(raw, build_dir, root, zephyr_root)
        project = [r for r in compilation["project"] if r["source"].startswith(PROJECT_ROOTS)]
        require(bool(project), "no project compile units identified")
        for row in project:
            name = row["source"]
            require(name in source and inspect(root, source[name]) == "HASH_MATCH",
                    "project compilation source not reconciled: " + name)
        archive_name, archive_record = recorded_artifact(root, build_dir, APP_TARGET, artifacts)
        archive = verified_snapshot(root, archive_record, temp, "libapp.a")
        members = run(temp, "ar", "t", str(archive)).splitlines()
        require(bool(members), "application archive empty")
        app, unmatched = match_archive(project, members)
        elf_name, elf_record = recorded_artifact(root, build_dir, ELF_TARGET, artifacts)
        ipc = [r["source"] for r in app if r["source"] in {
            "platform/zephyr/adapters/ipc.c", "platform/zephyr/runtime/src/ipc_fixture.c"}]
        # Build membership is not identical to linked code/data reachability.
        return {"profile": profile, "generated_manifest_sha256": digest(expected),
                "manifest_header": "BYTE_IDENTICAL", "manifest_header_sha256": header_record["sha256"],
                "build_ninja": graph_name, "build_ninja_sha256": graph_record["sha256"],
                "application_archive": archive_name, "application_archive_sha256": archive_record["sha256"],
                "elf_sha256": elf_record["sha256"],
                "project_compilation_to_archive": app, "unmatched_archive_members": unmatched,
                "compile_counts": {k: len(v) for k, v in compilation.items()},
                "zephyr_compilation_units": compilation["zephyr"],
                "generated_compilation_units": compilation["generated"],
                "other_compilation_units": compilation["other"],
                "ipc_compile_units": ipc,
                "app_target_dependencies": ninja("-t", "query", APP_TARGET),
                "elf_target_dependencies": ninja("-t", "query", ELF_TARGET),
                "runtime_component_graph": "UNRESOLVED_NOT_ADMITTED"}


def capture(root, build_root, zephyr_root, expected_commit):
    root = root.resolve()
    build_root = build_root.resolve()
    require(build_root.is_relative_to(root), "build outside checkout")
    require(zephyr_root.is_dir(), "Zephyr source unavailable")
    evidence = loads(read_bytes_confined(root, "native-build-evidence.json"))
    require(evidence["commit"] == expected_commit and evidence["tracked_source_clean"] is True,
            "incorrect native build provenance")
    source, artifacts = indexed(evidence["source"]), indexed(evidence["build_artifacts"])
    result = []
    for profile in PROFILES:
        configs = []
        for cfg in build_root.rglob(".config"):
            config_name = cfg.relative_to(root).as_posix()
            settings = read_settings(confined_bytes(root, config_name))
            if settings.get("CONFIG_ZARC_REFERENCE_PROFILE") == '"' + profile + '"':
                configs.append((cfg, safe_path(root, config_name)))
        require(len(configs) == 1, "ambiguous generated profile: " + profile)
        config_name = configs[0][0].relative_to(root).as_posix()
        require(config_name in artifacts and inspect(root, artifacts[config_name]) == "HASH_MATCH",
                "Kconfig provenance mismatch")
        # Twister places the generated Kconfig in <build>/zephyr/.config,
        # while Ninja, the application archive and generated ZARC header
        # belong to <build>. Do not mistake the Zephyr output subdirectory
        # for the build root or infer a root from an unrelated graph.
        config_path = configs[0][1]
        require(config_path.parent.name == "zephyr",
                "unexpected native Kconfig layout: " + config_name)
        profile_build = config_path.parent.parent
        require(profile_build.is_relative_to(build_root),
                "profile build root outside selected build directory")
        recorded_artifact(root, profile_build, "build.ninja", artifacts)
        inputs = resolved_inputs(root, profile_build, profile, source, artifacts)
        item = graph_for(root, profile_build, zephyr_root, profile, source, artifacts)
        item["resolved_configuration_inputs"] = inputs
        result.append(item)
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
        atomic_write(a.out, canonical(result))
        print(dumps({"status": result["status"], "commit": result["commit"],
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
