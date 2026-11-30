# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import architecture_build_probe as probe
import swe2_build_graph as build_graph
import swe2_native_evidence as native_evidence
from evidence_io import dumps, load as load_json
from swe2_native_evidence import indexed, requirement_allocations, suite_inventory
from target_manifest import generate
from wp01_graph import digest


REQUIRED_REPORT_SOURCES = (
    "platform/zephyr/runtime/CMakeLists.txt",
    "platform/zephyr/runtime/Kconfig",
    "platform/zephyr/runtime/prj.conf",
    "platform/zephyr/runtime/src/main.c",
    "platform/zephyr/runtime/src/provider_fixture.c",
    "platform/zephyr/adapters/observation_bus.c",
    "tools/target_manifest.py",
) + tuple("config/targets/native-sim-" + profile + ".json"
          for profile in native_evidence.PROFILES)


def write_bytes(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)


def record(name, raw):
    return {"path": name, "bytes": len(raw), "sha256": digest(raw)}


def artifact_record(root, path, raw):
    return record(path.relative_to(root).as_posix(), raw)


def copy_manifest(root, profile):
    source = ROOT / "config/targets" / ("native-sim-" + profile + ".json")
    target = root / "config/targets" / source.name
    write_bytes(target, source.read_bytes())
    return load_json(target)


class NativeEvidenceHardeningTests(unittest.TestCase):
    def graph_fixture(self, temporary):
        root = Path(temporary).resolve() / "repo"
        build = root / "build"
        zephyr = root / "zephyr-source"
        zephyr.mkdir(parents=True)
        manifest = copy_manifest(root, "companion")
        source_raw = b"int main(void) { return 0; }\n"
        graph_raw = b"rule cc\n  command = cc -c $in -o $out\n"
        archive_raw = b"private archive fixture; ar is mocked\n"
        elf_raw = b"private ELF fixture; never executed\n"
        raw = {
            "build.ninja": graph_raw,
            "generated/zarc_manifest.h": generate(manifest).encode("utf-8"),
            build_graph.APP_TARGET: archive_raw,
            build_graph.ELF_TARGET: elf_raw,
        }
        for name, contents in raw.items():
            write_bytes(build / name, contents)
        source_path = root / "src/main.c"
        write_bytes(source_path, source_raw)
        source = indexed([artifact_record(root, source_path, source_raw)])
        artifacts = indexed([artifact_record(root, build / name, contents)
                             for name, contents in raw.items()])
        return root, build, zephyr, source, artifacts, raw

    def test_graph_for_uses_distinct_verified_snapshots_end_to_end(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, build, zephyr, source, artifacts, raw = self.graph_fixture(temporary)
            snapshots = {}
            compilation = [{
                "directory": build.as_posix(),
                "file": "../src/main.c",
                "output": "app/main.c.obj",
                "command": "compiler command is evidence only and must not execute",
            }]

            def output(directory, *command):
                if command[0] == "ninja":
                    self.assertEqual(directory, build)
                    self.assertEqual(command[1], "-f")
                    graph_snapshot = Path(command[2])
                    self.assertNotEqual(graph_snapshot, build / "build.ninja")
                    self.assertEqual(graph_snapshot.name, "build.ninja")
                    self.assertEqual(graph_snapshot.read_bytes(), raw["build.ninja"])
                    snapshots["ninja"] = graph_snapshot
                    header_snapshot = graph_snapshot.parent / "zarc_manifest.h"
                    self.assertNotEqual(header_snapshot,
                                        build / "generated/zarc_manifest.h")
                    self.assertEqual(header_snapshot.read_bytes(),
                                     raw["generated/zarc_manifest.h"])
                    snapshots["header"] = header_snapshot
                    if command[3:] == ("-t", "compdb"):
                        return dumps(compilation)
                    if command[3:] == ("-t", "query", build_graph.APP_TARGET):
                        return "app/libapp.a: app/main.c.obj\n"
                    if command[3:] == ("-t", "query", build_graph.ELF_TARGET):
                        return "zephyr/zephyr.elf: app/libapp.a\n"
                    self.fail("unexpected Ninja arguments: " + repr(command))
                if command[:2] == ("ar", "t"):
                    archive_snapshot = Path(command[2])
                    self.assertEqual(Path(directory).resolve(), snapshots["ninja"].parent.resolve())
                    self.assertNotEqual(archive_snapshot, build / build_graph.APP_TARGET)
                    self.assertEqual(archive_snapshot.name, "libapp.a")
                    self.assertEqual(archive_snapshot.read_bytes(), raw[build_graph.APP_TARGET])
                    snapshots["archive"] = archive_snapshot
                    return "main.c.obj\n"
                self.fail("unexpected external command: " + repr(command))

            with mock.patch.object(build_graph, "run", side_effect=output):
                result = build_graph.graph_for(root, build, zephyr, "companion",
                                               source, artifacts)

            self.assertEqual(len(set(snapshots.values())), 3)
            self.assertEqual(result["manifest_header"], "BYTE_IDENTICAL")
            self.assertEqual(result["manifest_header_sha256"],
                             digest(raw["generated/zarc_manifest.h"]))
            self.assertEqual(result["build_ninja"], "build/build.ninja")
            self.assertEqual(result["application_archive"], "build/app/libapp.a")
            self.assertEqual(result["project_compilation_to_archive"], [{
                "source": "src/main.c",
                "object": "app/main.c.obj",
                "archive_member": "main.c.obj",
                "status": "ARCHIVE_MEMBER_MATCH",
            }])
            self.assertEqual(result["unmatched_archive_members"], [])
            self.assertEqual(result["compile_counts"]["project"], 1)
            self.assertIn("app/main.c.obj", result["app_target_dependencies"])
            self.assertIn("app/libapp.a", result["elf_target_dependencies"])

    def test_graph_for_checks_generated_header_contents_not_only_its_hash(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, build, zephyr, source, artifacts, raw = self.graph_fixture(temporary)
            name = "generated/zarc_manifest.h"
            bad_header = b"/* valid provenance, wrong generated contents */\n"
            write_bytes(build / name, bad_header)
            artifacts["build/" + name] = artifact_record(root, build / name, bad_header)
            with mock.patch.object(build_graph, "run") as run:
                with self.assertRaisesRegex(ValueError, "actual generated manifest mismatch"):
                    build_graph.graph_for(root, build, zephyr, "companion", source, artifacts)
            run.assert_not_called()

    def test_graph_for_parses_ninja_compdb_strictly(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, build, zephyr, source, artifacts, _ = self.graph_fixture(temporary)
            row = json.dumps({
                "directory": build.as_posix(),
                "file": "../src/main.c",
                "output": "app/main.c.obj",
            })
            payloads = [
                ("duplicate", row[:-1] + ',"file":"../src/other.c"}]',
                 "duplicate JSON field: file"),
            ]
            payloads.extend(("nonfinite", row[:-1] + ',"value":' + token + "}]",
                             "nonfinite JSON number")
                            for token in ("NaN", "Infinity", "-Infinity", "1e999"))
            for kind, payload, message in payloads:
                with self.subTest(kind=kind, payload=payload):
                    with mock.patch.object(build_graph, "run", return_value=payload) as run:
                        with self.assertRaisesRegex(ValueError, message):
                            build_graph.graph_for(root, build, zephyr, "companion",
                                                  source, artifacts)
                    run.assert_called_once()
                    self.assertEqual(run.call_args.args[4:], ("-t", "compdb"))

    def test_build_graph_capture_passes_each_profile_ninja_root(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve() / "repo"
            build_root = root / "build"
            zephyr = root / "zephyr-source"
            zephyr.mkdir(parents=True)
            commit = "a" * 40
            artifacts = []
            for profile in build_graph.PROFILES:
                config = build_root / profile / "zephyr/.config"
                raw = ('CONFIG_ZARC_REFERENCE_PROFILE="' + profile + '"\n').encode("ascii")
                write_bytes(config, raw)
                artifacts.append(artifact_record(root, config, raw))
                ninja = build_root / profile / "build.ninja"
                graph_raw = b"rule cc\n  command = cc -c $in -o $out\n"
                write_bytes(ninja, graph_raw)
                artifacts.append(artifact_record(root, ninja, graph_raw))
            evidence = {
                "commit": commit,
                "tracked_source_clean": True,
                "source": [],
                "build_artifacts": artifacts,
            }
            write_bytes(root / "native-build-evidence.json", dumps(evidence).encode("utf-8"))

            def fake_graph(root_arg, build_arg, zephyr_arg, profile, source, artifacts):
                self.assertEqual(root_arg, root)
                self.assertEqual(zephyr_arg, zephyr)
                self.assertEqual(source, {})
                self.assertEqual(set(artifacts), {row["path"] for row in evidence["build_artifacts"]})
                return {"profile": profile,
                        "build_dir": build_arg.relative_to(root).as_posix()}

            with mock.patch.object(build_graph, "graph_for", side_effect=fake_graph) as graph, \
                    mock.patch.object(build_graph, "resolved_inputs", return_value={"fixture": True}) as inputs:
                result = build_graph.capture(root, build_root, zephyr, commit)
            self.assertEqual(inputs.call_count, len(build_graph.PROFILES))

            expected = [build_root / profile for profile in build_graph.PROFILES]
            self.assertEqual([call.args[1] for call in graph.call_args_list], expected)
            self.assertTrue(all(path.is_dir() for path in expected))
            self.assertEqual([row["build_dir"] for row in result["profiles"]],
                             ["build/" + profile
                              for profile in build_graph.PROFILES])

            # A real file without its matching provenance must not be used.
            missing = dict(evidence, build_artifacts=[
                row for row in artifacts
                if row["path"] != "build/companion/build.ninja"
            ])
            write_bytes(root / "native-build-evidence.json",
                        dumps(missing).encode("utf-8"))
            with mock.patch.object(build_graph, "graph_for") as graph, \
                    mock.patch.object(build_graph, "resolved_inputs") as inputs:
                with self.assertRaisesRegex(ValueError, "missing or unverifiable"):
                    build_graph.capture(root, build_root, zephyr, commit)
                graph.assert_not_called()
                inputs.assert_not_called()

    def test_report_reconciles_checkout_relative_companion_paths(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve() / "repo"
            archive = root / "archive"
            commit = "a" * 40
            for profile in native_evidence.PROFILES:
                copy_manifest(root, profile)
            write_bytes(root / "docs/architecture/12-Requirements-Verification.csv",
                        b"ID\nR1\n")
            write_bytes(root / "docs/realization/component-catalog.json",
                        dumps({"components": [{"id": "C1", "requirements": ["R1"]}]}
                              ).encode("utf-8"))

            manifest_paths = ["config/targets/native-sim-" + p + ".json"
                              for p in native_evidence.PROFILES]
            allocation_paths = ["docs/architecture/12-Requirements-Verification.csv",
                                "docs/realization/component-catalog.json"]
            committed = {name: (root / name).read_bytes()
                         for name in manifest_paths + allocation_paths}

            folder = "twister-out/companion"
            config = (b'CONFIG_ZARC_REFERENCE_PROFILE="companion"\n'
                      b"CONFIG_NVS=y\nCONFIG_PM_DEVICE_RUNTIME=y\nCONFIG_ZBUS=y\n")
            archived = {
                folder + "/.config": config,
                folder + "/zephyr.dts": b"/dts-v1/;\n",
                folder + "/zephyr.map": b"fixture memory map\n",
                "twister-out/twister.json": dumps({"testsuites": [{
                    "name": "native.suite",
                    "platform": "native_sim/native/64",
                    "status": "passed",
                    "testcases": [{"status": "passed"}],
                }]}).encode("utf-8"),
            }
            for name, raw in archived.items():
                write_bytes(archive / name, raw)
            artifacts = [record(name, raw) for name, raw in archived.items()]
            elf_name = folder + "/zephyr.elf"
            elf_raw = b"private companion ELF fixture; not archived\n"
            artifacts.append(record(elf_name, elf_raw))
            companion_names = (folder + "/.config", folder + "/zephyr.dts",
                               folder + "/zephyr.map", elf_name)
            by_name = {row["path"]: row for row in artifacts}
            build = {
                "commit": commit,
                "tracked_source_clean": True,
                "source": [record(name, committed.get(name, b""))
                           for name in REQUIRED_REPORT_SOURCES],
                "build_artifacts": artifacts,
            }
            companion = {
                "commit": commit,
                "status": "BUILD_INVENTORY_ONLY_NOT_ADMITTED",
                "artifacts": [dict(by_name[name]) for name in companion_names],
                "resolved_settings": {},
                "elf_sections": "fixture sections\n",
                "elf_symbols": {},
            }
            write_bytes(archive / "native-build-evidence.json", dumps(build).encode("utf-8"))
            write_bytes(archive / "companion-build-inventory.json",
                        dumps(companion).encode("utf-8"))

            def inspect_fixture(checkout, source_record):
                # Simulate the working files changing after source inspection.
                name = source_record["path"]
                if name in committed:
                    write_bytes(checkout / name, b"changed working input\n")
                return "HASH_MATCH"

            for name in allocation_paths:
                write_bytes(root / name, b"changed working allocation\n")
            with (
                mock.patch.object(native_evidence, "inspect_source",
                                  side_effect=inspect_fixture) as inspect_source,
                mock.patch.object(native_evidence, "require_checkout_revision") as revision,
                mock.patch.object(native_evidence, "committed_source",
                                  side_effect=lambda checkout, expected, name: committed[name]) as snapshot,
            ):
                result = native_evidence.report(root, archive, commit)

            self.assertEqual(snapshot.call_args_list,
                             [mock.call(root, commit, name) for name in manifest_paths + allocation_paths])
            self.assertEqual(revision.call_args_list, [mock.call(root, commit)] * 2)
            self.assertEqual(inspect_source.call_count, len(REQUIRED_REPORT_SOURCES))
            self.assertEqual((result["requirements"], result["primary_allocations"]), (1, 1))
            self.assertEqual(result["twister_results_archive"], "HASH_MATCH")
            self.assertEqual(result["twister_suite_inventory"][0]["name"], "native.suite")
            companion_profile = next(row for row in result["profiles"]
                                     if row["profile"] == "companion")
            self.assertEqual(companion_profile["configuration"],
                             "SUPPLIED_RESOLVED_FEATURES_MATCH")
            self.assertEqual(companion_profile["artifact_records"], {
                ".config": "HASH_MATCH",
                "zephyr.dts": "HASH_MATCH",
                "zephyr.map": "HASH_MATCH",
            })
            provenance = companion_profile["companion_provenance"]
            self.assertEqual({kind: value["path"] for kind, value in provenance.items()}, {
                ".config": folder + "/.config",
                "zephyr.dts": folder + "/zephyr.dts",
                "zephyr.elf": elf_name,
                "zephyr.map": folder + "/zephyr.map",
            })
            self.assertEqual({kind: value["archive"] for kind, value in provenance.items()}, {
                ".config": "HASH_MATCH",
                "zephyr.dts": "HASH_MATCH",
                "zephyr.elf": "NOT_ARCHIVED",
                "zephyr.map": "HASH_MATCH",
            })
            self.assertNotIn("twister-out/twister-out/", dumps(result))

    def probe_fixture(self, temporary):
        root = Path(temporary).resolve() / "repo"
        build = root / "build"
        folder = build / "companion/zephyr"
        raw = {
            ".config": (b'CONFIG_ZARC_REFERENCE_PROFILE="companion"\n'
                        b"CONFIG_MAIN_STACK_SIZE=2048\n"),
            "zephyr.dts": b"/dts-v1/;\n",
            "zephyr.map": b"fixture memory map\n",
            "zephyr.elf": b"\x7fELF private fixture; never executed\n",
        }
        for name, contents in raw.items():
            write_bytes(folder / name, contents)
        return root, build, folder, raw

    def test_probe_hashes_and_snapshots_once_and_analyzes_private_elf(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, build, folder, raw = self.probe_fixture(temporary)
            names = (".config", "zephyr.dts", "zephyr.map", "zephyr.elf")
            artifact_calls = []
            snapshot_calls = []
            analysis_paths = []
            sections = "section bytes\n.text 16\n"
            real_artifact = probe.artifact
            real_snapshot = probe.verified_snapshot

            def counted_artifact(root_arg, path, contents):
                artifact_calls.append(path.relative_to(root_arg).as_posix())
                return real_artifact(root_arg, path, contents)

            def counted_snapshot(root_arg, snapshot_record, directory,
                                 name="verified-artifact"):
                target = real_snapshot(root_arg, snapshot_record, directory, name)
                snapshot_calls.append((snapshot_record["path"], target))
                return target

            def output(command, **kwargs):
                self.assertTrue(kwargs.get("text"))
                if command[0] == "nm":
                    self.assertEqual(command[1:3], ["-S", "--defined-only"])
                    elf = Path(command[-1])
                    self.assertNotEqual(elf, folder / "zephyr.elf")
                    self.assertEqual(elf.read_bytes(), raw["zephyr.elf"])
                    analysis_paths.append(elf)
                    write_bytes(folder / "zephyr.elf", b"replaced during mocked nm\n")
                    return ("00000000 00000004 B commands\n"
                            "00000010 00000008 B worker_stack\n")
                if command[0] == "size":
                    self.assertEqual(command[1], "-A")
                    elf = Path(command[-1])
                    self.assertEqual(elf.read_bytes(), raw["zephyr.elf"])
                    analysis_paths.append(elf)
                    return sections
                if command[0] == "git":
                    self.assertIn("rev-parse", command)
                    return "a" * 40 + "\n"
                self.fail("unexpected external command: " + repr(command))

            with mock.patch.object(probe, "artifact", side_effect=counted_artifact), \
                    mock.patch.object(probe, "verified_snapshot",
                                      side_effect=counted_snapshot), \
                    mock.patch.object(probe, "checked_output", side_effect=output):
                result = probe.capture(root, build)

            expected_paths = ["build/companion/zephyr/" + name for name in names]
            expected_snapshot_paths = ["companion/zephyr/" + name for name in names]
            self.assertEqual(artifact_calls, expected_paths)
            self.assertEqual([name for name, _ in snapshot_calls], expected_snapshot_paths)
            self.assertEqual([target.name for _, target in snapshot_calls], list(names))
            self.assertEqual(analysis_paths[0], analysis_paths[1])
            self.assertNotEqual(analysis_paths[0], folder / "zephyr.elf")
            self.assertEqual((folder / "zephyr.elf").read_bytes(), b"replaced during mocked nm\n")
            self.assertEqual(result["commit"], "a" * 40)
            self.assertEqual(result["artifacts"], [
                artifact_record(root, folder / name, raw[name]) for name in names
            ])
            self.assertEqual(result["elf_symbols"], {"commands": [4], "worker_stack": [8]})
            self.assertEqual(result["elf_sections"], sections)
            self.assertEqual(result["unresolved_symbols"],
                             ["replies", "lab_queue", "zarc_observations"])

    def test_probe_rejects_duplicate_profile_config_lines(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, build, folder, _ = self.probe_fixture(temporary)
            write_bytes(folder / ".config",
                        b'CONFIG_ZARC_REFERENCE_PROFILE="companion"\n'
                        b'CONFIG_ZARC_REFERENCE_PROFILE="companion"\n')
            with mock.patch.object(probe, "checked_output") as output:
                with self.assertRaisesRegex(ValueError, "duplicate native setting"):
                    probe.capture(root, build)
            output.assert_not_called()

    def test_probe_ignores_comments_containing_companion_profile_text(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, build, folder, _ = self.probe_fixture(temporary)
            write_bytes(build / "comments/zephyr/.config",
                        b'# CONFIG_ZARC_REFERENCE_PROFILE="companion" is documentation\n'
                        b'# note: CONFIG_ZARC_REFERENCE_PROFILE="companion"\n')

            def output(command, **kwargs):
                if command[0] == "nm":
                    return ""
                if command[0] == "size":
                    return "section bytes\n"
                if command[0] == "git":
                    return "a" * 40 + "\n"
                self.fail("unexpected external command: " + repr(command))

            with mock.patch.object(probe, "checked_output", side_effect=output):
                result = probe.capture(root, build)
            self.assertEqual(result["resolved_settings"]["CONFIG_ZARC_REFERENCE_PROFILE"],
                             '"companion"')
            self.assertEqual(result["artifacts"][0]["path"],
                             "build/companion/zephyr/.config")

    def test_duplicate_twister_suite_names_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "missing or duplicate suite identity"):
            suite_inventory({"testsuites": [
                {"name": "native.suite", "platform": "native_sim/native/64",
                 "status": "passed", "testcases": []},
                {"name": "native.suite", "platform": "another/platform",
                 "status": "failed", "testcases": []},
            ]})

    def test_duplicate_component_ids_are_rejected_even_with_distinct_allocations(self):
        requirements = [{"ID": "R1"}, {"ID": "R2"}]
        catalog = {"components": [
            {"id": "C1", "requirements": ["R1"]},
            {"id": "C1", "requirements": ["R2"]},
        ]}
        with self.assertRaisesRegex(ValueError, "invalid or duplicate component ID"):
            requirement_allocations(requirements, catalog)


if __name__ == "__main__":
    unittest.main()
