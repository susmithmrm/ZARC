# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Paired setup/build and threshold-change comparison on one pinned Zephyr runner."""
import argparse
import difflib
import hashlib
import json
from pathlib import Path
import shlex
import shutil
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = "413b789deb391d3a37d06b463288a5fe765ee57e"
BOARD = "native_sim/native/64"
SCENARIOS = ("nominal", "stale", "invalid", "duplicate")
KINDS = ("upstream", "zarc")
SOURCES = {
    "upstream": ("examples/thermal/wp01_upstream_ztest.c", "on_threshold = 40000", "on_threshold = 46000"),
    "zarc": ("ports/zephyr/replay/main.c", "{25000,40000,20}", "{25000,46000,20}"),
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def unique(items):
    result = {}
    for key, value in items:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def parse(log, prefix, phase):
    require(log.stat().st_size <= 65536, "provider log exceeds limit")
    lines = log.read_text(encoding="utf-8").splitlines()
    frames = {name: [] for name in SCENARIOS}
    complete = False
    for line in lines:
        if line == prefix + "_REPLAY_COMPLETE":
            require(not complete, "duplicate replay completion")
            complete = True
        elif line.startswith(prefix + "_FRAME "):
            require(not complete, "late frame")
            _, scenario, payload = line.split(" ", 2)
            require(scenario in frames and len(frames[scenario]) < 5, "unexpected frame")
            frames[scenario].append(json.loads(payload, object_pairs_hook=unique))
    require(complete, "provider did not complete")
    for s, name in enumerate(SCENARIOS):
        expected = []
        for i, t in enumerate((20000, 35000, 45000, 35000, 25000)):
            fault = (0, 7, 3, 8)[s] if i >= 3 else 0
            demand = 1000 if fault or (phase == "setup" and i in (2, 3)) else 0
            expected.append({
                "generation": i, "now_ms": i * 10, "sequence": 2 if s == 3 and i == 3 else i,
                "measured_ms": 9 if s == 1 and i == 3 else i * 10, "temperature_mc": t,
                "input_quality": 0 if s == 2 and i == 3 else 1,
                "simulated_demand_permille": demand, "fault": fault,
            })
        require(all(type(row) is dict and all(type(value) is int for value in row.values())
                    for row in frames[name]) and frames[name] == expected, f"{phase}/{name}: oracle mismatch")
    return frames


def edit(kind, source):
    _, before, after = SOURCES[kind]
    require(source.count(before) == 1 and after not in source, f"{kind}: one exact source edit expected")
    return source.replace(before, after, 1)


def stage(root, app, kind):
    app.mkdir()
    sources = "main.c ${SHARED_ROOT}/src/control.c"
    if kind == "zarc":
        sources += " ${SHARED_ROOT}/src/observation_codec.c"
    (app / "CMakeLists.txt").write_text(
        "cmake_minimum_required(VERSION 3.20)\n"
        "find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})\n"
        "project(wp01_comparison)\n"
        + f'target_sources(app PRIVATE {sources})\n'
        + 'target_include_directories(app PRIVATE ${SHARED_ROOT}/include ${SHARED_ROOT}/examples/thermal)\n',
        encoding="utf-8",
    )
    shutil.copyfile(root / "ports/zephyr/replay/prj.conf", app / "prj.conf")
    shutil.copyfile(root / SOURCES[kind][0], app / "main.c")


def run(argv, cwd, out, tag, budget):
    start = time.monotonic_ns()
    report = {"argv": [str(part) for part in argv], "cwd": str(cwd), "timeout_s": budget}
    try:
        with (out / (tag + "-stdout.txt")).open("wb") as stdout, (out / (tag + "-stderr.txt")).open("wb") as stderr:
            done = subprocess.run(report["argv"], cwd=cwd, stdout=stdout, stderr=stderr, timeout=budget)
        report["exit"] = done.returncode
        require(done.returncode == 0, f"{tag}: failed with {done.returncode}")
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        report["error"] = str(error)
        raise
    finally:
        report["wall_ns"] = time.monotonic_ns() - start
        dump(out / (tag + "-command.json"), report)


def common_compile(build, app, root):
    rows = json.loads((build / "compile_commands.json").read_text(encoding="utf-8"))
    subject = (root / "src/control.c").resolve()
    found = [row for row in rows
             if (Path(row["directory"]) / row["file"]).resolve() == subject]
    require(len(found) == 1, "expected one compiler invocation for shared controller")
    row, = found
    command = row.get("arguments") or shlex.split(row["command"])
    return [arg.replace(str(build), "$BUILD").replace(str(app), "$APP") for arg in command]


def compare(workspace, evidence, scratch):
    workspace, evidence, scratch = map(Path.resolve, (workspace, evidence, scratch))
    evidence.mkdir()
    scratch.mkdir()
    git = lambda *args: subprocess.check_output(["git", *args], text=True).strip()
    require(not git("-C", str(ROOT), "status", "--porcelain", "--untracked-files=no"), "tracked checkout is dirty")
    revision = git("-C", str(ROOT), "rev-parse", "HEAD")
    zephyr = git("-C", str(workspace / "zephyr"), "rev-parse", "HEAD")
    require(zephyr == UPSTREAM, "Zephyr revision is not the selected upstream pin")
    run(["west", "manifest", "--freeze", "--active-only"], workspace, evidence, "zephyr-manifest", 30)
    run(["cc", "--version"], workspace, evidence, "compiler", 30)
    run(["west", "--version"], workspace, evidence, "west", 30)
    run(["cmake", "--version"], workspace, evidence, "cmake", 30)
    run(["uname", "-a"], workspace, evidence, "runner", 30)
    dump(evidence / "identity.json", {"zarc_revision": revision, "zephyr_revision": zephyr, "board": BOARD,
         "source_sha256": {p: sha(ROOT / p) for p in (SOURCES["upstream"][0], SOURCES["zarc"][0],
                                                      "src/control.c", "include/zarc/control.h",
                                                      "src/observation_codec.c", "examples/thermal/reference_scenario.h")},
         "manifest_sha256": sha(evidence / "zephyr-manifest-stdout.txt")})
    matrices = {}
    for phase, order in (("setup", KINDS), ("change", tuple(reversed(KINDS)))):
        matrices[phase] = {}
        for kind in order:
            out = evidence / f"{phase}-{kind}"
            out.mkdir()
            app, build = scratch / f"app-{kind}", scratch / f"build-{kind}"
            start = time.monotonic_ns()
            if phase == "setup":
                stage(ROOT, app, kind)
                argv = ["west", "build", "-o=-j2", "-b", BOARD, "-d", build, app,
                        "--", f"-DSHARED_ROOT={ROOT}", "-DCMAKE_EXPORT_COMPILE_COMMANDS=ON"]
            else:
                path = app / "main.c"
                original = path.read_text(encoding="utf-8")
                changed = edit(kind, original)
                path.write_text(changed, encoding="utf-8")
                patch = difflib.unified_diff(original.splitlines(True), changed.splitlines(True), "before", "after")
                (out / "source-change.diff").write_text("".join(patch), encoding="utf-8")
                argv = ["west", "build", "-o=-j2", "-d", build]
            dump(out / "file-preparation.json", {"wall_ns": time.monotonic_ns() - start})
            for name in ("main.c", "prj.conf", "CMakeLists.txt"):
                shutil.copyfile(app / name, out / name)
            run(argv, workspace, out, "build", 300)
            binary = build / "zephyr" / "zephyr.exe"
            args = common_compile(build, app, ROOT)
            dump(out / "build-identity.json", {"binary_sha256": sha(binary), "compile_command": args,
                 "resolved_config_sha256": sha(build / "zephyr" / ".config")})
            shutil.copyfile(build / "zephyr" / ".config", out / "resolved.config")
            run([binary], workspace, out, "replay", 30)
            prefix = "UPSTREAM" if kind == "upstream" else "ZARC"
            frames = parse(out / "replay-stdout.txt", prefix, phase)
            dump(out / "matched-frames.json", frames)
            matrices[phase][kind] = (frames, args)
        require(matrices[phase]["upstream"] == matrices[phase]["zarc"], "frame or common compiler invocation mismatch")
    require(matrices["setup"]["upstream"][0] != matrices["change"]["upstream"][0], "no observed difference")
    dump(evidence / "comparison.json", {"verdict": "MATCHED_LOGICAL_FRAMES_AND_COMMON_COMPILE",
         "phases": {"setup": {"order": KINDS, "vectors": 20}, "change": {"order": tuple(reversed(KINDS)), "vectors": 20}},
         "measured": "One automated build/run and recorded wall durations per path per phase",
         "excluded": ["human effort", "codec equivalence", "full assurance equivalence", "AUTOSAR",
                      "independent acceptance", "supplier baseline", "physical execution"],
         "qualification_asserted": False, "independent_review": "OPEN"})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("workspace", "evidence", "scratch"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    compare(args.workspace, args.evidence, args.scratch)


if __name__ == "__main__":
    main()
