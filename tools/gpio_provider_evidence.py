# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Verify opposite GPIO provider selections and retain scoped same-source evidence."""
import argparse
import hashlib
import json
from pathlib import Path
import re

APP = Path("ports/zephyr/gpio_provider")
ZEPHYR = "413b789deb391d3a37d06b463288a5fe765ee57e"
PROFILES = {"virtual": ("native_sim/native/64", "provider_virtual.c"),
            "board": ("nucleo_f446re", "provider_board.c")}


def need(ok, problem):
    if not ok:
        raise ValueError(problem)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, data):
    path.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def selected(db, app, profile):
    files = []
    for row in db:
        path = (Path(row["directory"]) / row["file"]).resolve()
        if path.parent == app and path.suffix == ".c":
            files.append(path.name)
    needed = ["sampling.c", PROFILES[profile][1]]
    need(sorted(files) == sorted(needed), f"{profile}: wrong app translation units: {files}")
    return sorted(files)


def configuration(text, profile):
    lines = text.splitlines()
    need("CONFIG_GPIO=y" in lines, "GPIO not configured")
    for flag in ("GPIO_EMUL", "ZTEST"):
        want = profile == "virtual"
        need((f"CONFIG_{flag}=y" in lines) == want, f"{profile}: unexpected {flag}")


def verify_virtual(stdout):
    samples = [line for line in stdout.splitlines() if line.startswith("ZARC_GPIO_SAMPLE ")]
    need(samples == ["ZARC_GPIO_SAMPLE SIMULATED 0", "ZARC_GPIO_SAMPLE SIMULATED 1"],
         "native input did not report two ordered simulated observations")
    return [0, 1]


def capture(profile, root, build, evidence):
    root, build, evidence = [path.resolve() for path in (root, build, evidence)]
    app = (root / APP).resolve()
    db = build / "compile_commands.json"
    need(0 < db.stat().st_size <= 16 * 1024 * 1024, "compile database bounds")
    sources = selected(json.loads(db.read_text(encoding="utf-8")), app, profile)
    configuration((build / "zephyr" / ".config").read_text(encoding="utf-8"), profile)
    need((evidence / "zephyr-commit.txt").read_text().strip() == ZEPHYR, "unexpected upstream revision")
    revision = (evidence / "zarc-commit.txt").read_text().strip()
    need(re.fullmatch(r"[a-f0-9]{40}", revision), "source revision identity")
    binary = build / "zephyr" / ("zephyr.exe" if profile == "virtual" else "zephyr.elf")
    board, _ = PROFILES[profile]
    observed = None
    if profile == "virtual":
        stdout = (evidence / "virtual-stdout.txt").read_text(encoding="utf-8")
        observed = verify_virtual(stdout)
    else:
        symbols = (evidence / "board-symbols.txt").read_text(encoding="utf-8")
        need("fixture_sample" in symbols and "gpio_emul" not in symbols, "board symbol closure")
        need(b"BOARD_INPUT" in binary.read_bytes() and b"SIMULATED" not in binary.read_bytes(),
             "board provider provenance marker or exclusion mismatch")
    result = {"profile": profile, "target": board, "zephyr_commit": ZEPHYR, "source_commit": revision,
              "app_translation_units": sources, "compile_database_sha256": digest(db),
              "manifest_sha256": digest(evidence / "zephyr-frozen.yml"),
              "shared_app": {name: digest(app / name) for name in ("sampling.c", "sampling.h", "prj.conf")},
              "binary_sha256": digest(binary), "simulated_observations": observed,
              "physical_execution": "NOT RUN", "approval": "OPEN"}
    result["retained_sha256"] = {name: digest(evidence / name) for name in
        (("resolved.config", "virtual-stdout.txt") if profile == "virtual" else
         ("resolved.config", "board-symbols.txt"))}
    return result


def compare(first, second, sha):
    reports = {}
    for folder in (first, second):
        record = json.loads((folder / "provider.json").read_text(encoding="utf-8"))
        profile = record["profile"]
        need(profile in PROFILES and profile not in reports and record["target"] == PROFILES[profile][0],
             "expected opposite provider profiles")
        need(record["source_commit"] == sha and record["zephyr_commit"] == ZEPHYR and
             record["app_translation_units"] == sorted(["sampling.c", PROFILES[profile][1]]) and
             record["physical_execution"] == "NOT RUN" and record["approval"] == "OPEN",
             "provider or checkout identity mismatch")
        for name in ("resolved.config", "virtual-stdout.txt" if profile == "virtual" else "board-symbols.txt"):
            need(record["retained_sha256"][name] == digest(folder / name), "provider artifact mismatch")
        reports[profile] = record
    v, b = [reports[p] for p in ("virtual", "board")]
    need(v["shared_app"] == b["shared_app"] and v["manifest_sha256"] == b["manifest_sha256"]
         and v["binary_sha256"] != b["binary_sha256"],
         "same app and upstream manifest, distinct executables required")
    need(v["simulated_observations"] == [0, 1] and b["simulated_observations"] is None,
         "provider evidence scope mismatch")
    return {"schema": 1, "source_commit": sha, "providers": reports, "same_app": True,
            "result": "SIMULATED_GPIO_OBSERVED_BOARD_PROVIDER_BUILD_ONLY",
            "physical_execution": "NOT RUN", "approval": "OPEN"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    cap = modes.add_parser("capture")
    cap.add_argument("profile", choices=PROFILES)
    for name in ("root", "build", "evidence"):
        cap.add_argument(name, type=Path)
    cmp = modes.add_parser("compare")
    cmp.add_argument("virtual", type=Path)
    cmp.add_argument("board", type=Path)
    cmp.add_argument("sha")
    cmp.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.mode == "capture":
        write(args.evidence / "provider.json", capture(args.profile, args.root, args.build, args.evidence))
    else:
        write(args.output, compare(args.virtual, args.board, args.sha))


if __name__ == "__main__":
    main()
