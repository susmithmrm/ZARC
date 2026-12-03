# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Inventory one actual host application deployment candidate and its build-only dependency."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from lab_recording import loads, require

EXPECTED = {"zarc_record": "EXECUTABLE", "zarc": "STATIC_LIBRARY"}
LIMIT = 1024 * 1024


def read(path):
    require(path.is_file() and not path.is_symlink(), "plain input required")
    with path.open("rb") as f:
        data = f.read(LIMIT + 1)
    require(0 < len(data) <= LIMIT, "input size")
    return loads(data.decode("utf-8"))


def command(*args):
    return subprocess.check_output(args, timeout=90, text=True)


def path_below(root, name):
    require(type(name) is str and name and not Path(name).is_absolute(), "relative build path required")
    p = root / name
    require(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(root.resolve()),
            "artifact must stay in the build")
    return p


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def policies(data):
    require(type(data) is dict and data.keys() == {"schema", "scope", "units"} and
            type(data["schema"]) is int and data["schema"] == 1 and
            data["scope"] == "OFFLINE_HOST_FIXTURE_CANDIDATE", "scope")
    units = data["units"]
    require(type(units) is dict and units.keys() == EXPECTED.keys(), "selected artifact ownership coverage")
    app, archive = units["zarc_record"], units["zarc"]
    require(type(app) is dict and app.keys() == {"kind", "owner_role", "replacement", "activation", "recovery"} and
            type(archive) is dict and archive.keys() == {"kind", "owner_role", "included_in"},
            "missing owner or lifecycle policy")
    require(all(type(row["owner_role"]) is str and 0 < len(row["owner_role"].strip()) <= 96
                for row in (app, archive)), "missing owner role")
    require((app["kind"], app["replacement"], app["activation"], app["recovery"]) ==
            ("WHOLE_HOST_EXECUTABLE", "REPLACE_WITH_EXACT_MATCHED_EXECUTABLE_WHILE_STOPPED",
             "EXPLICIT_LOCAL_REPLAY_ONLY", "RESTORE_EXACT_PRIOR_EXECUTABLE_OFFLINE"),
            "unsupported or missing replacement, activation or recovery constraint")
    require((archive["kind"], archive["included_in"]) == ("BUILD_INPUT_NOT_DEPLOYABLE", "zarc_record"),
            "static archive may not become an independent deployment")
    return units


def target_reply(build):
    replies = build / ".cmake/api/v1/reply"
    indexes = list(replies.glob("index-*.json"))
    require(len(indexes) == 1, "one CMake File API index required")
    idx = read(indexes[0])
    model = read(path_below(replies, idx["reply"]["codemodel-v2"]["jsonFile"]))
    configs = model["configurations"]
    require(len(configs) == 1 and configs[0]["name"] == "Release", "exact build configuration")
    entries = [t for t in configs[0]["targets"] if t["name"] in EXPECTED]
    require(len(entries) == len(EXPECTED) and {e["name"] for e in entries} == EXPECTED.keys(),
            "selected targets must be uniquely resolved")
    items = {e["name"]: read(path_below(replies, e["jsonFile"])) for e in entries}
    for entry in entries:
        item = items[entry["name"]]
        require(item["id"] == entry["id"] and item["name"] == entry["name"] and
                item["type"] == EXPECTED[item["name"]] and "install" not in item and
                len(item.get("artifacts", [])) == 1, "target policy differs from actual CMake model")
    require([d["id"] for d in items["zarc_record"].get("dependencies", [])] == [items["zarc"]["id"]] and
            not items["zarc"].get("dependencies"), "selected deployment dependency scope changed")
    return items


def inventory(build, policy):
    validated = policies(policy)
    return [{"target": name, "cmake_kind": item["type"], "artifact": path.name,
             "sha256": sha(path), "bytes": path.stat().st_size, "declaration": validated[name]}
            for name, item in sorted(target_reply(build).items())
            for path in [path_below(build, item["artifacts"][0]["path"])]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("policy", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    policy = read(args.policy)
    policies(policy)
    revision = command("git", "rev-parse", "HEAD").strip()
    require(not command("git", "status", "--porcelain", "--untracked-files=no"), "tracked checkout is not clean")
    args.output.mkdir()
    build = (args.output / "cmake-build").resolve()
    query = build / ".cmake/api/v1/query"
    query.mkdir(parents=True)
    (query / "codemodel-v2").touch()
    logs = command("cmake", "-S", ".", "-B", str(build), "-DCMAKE_BUILD_TYPE=Release", "-DBUILD_TESTING=OFF")
    logs += command("cmake", "--build", str(build), "--target", "zarc_record")
    items = inventory(build, policy)
    result = {"schema": 1, "source_commit": revision, "candidate_scope": policy["scope"],
              "policy_sha256": sha(args.policy), "artifacts": items,
              "outside_scope": ["firmware", "bootloader", "separate provider binaries", "deployed configuration",
                                "calibration", "models", "other host build targets"],
              "physical_activation": "NOT RUN", "replacement_execution": "NOT RUN",
              "recovery_execution": "NOT RUN", "owner_confirmation": "OPEN", "release_admission": "OPEN"}
    (args.output / "host-build.log").write_text(logs, encoding="utf-8")
    (args.output / "deployment-unit-inventory.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
