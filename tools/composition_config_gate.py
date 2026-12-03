# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Check the lab product intent against effective Zephyr build artifacts."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

SYMBOL = re.compile(r"CONFIG_[A-Z0-9_]+")
ASSIGNED = re.compile(r"(CONFIG_[A-Z0-9_]+)=(.+)")
DISABLED = re.compile(r"# (CONFIG_[A-Z0-9_]+) is not set")
NODE_PATH = re.compile(r"/[A-Za-z0-9,._+@/-]+")


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key: {key}")
        result[key] = value
    return result


def read(path, limit):
    with path.open("rb") as source:
        data = source.read(limit + 1)
    if not 0 < len(data) <= limit:
        raise ValueError(f"{path.name}: input size outside bounds")
    return data


def config_values(lines):
    pairs = []
    for line in lines.splitlines():
        enabled = ASSIGNED.fullmatch(line)
        disabled = DISABLED.fullmatch(line)
        if enabled:
            pairs.append(enabled.groups())
        elif disabled:
            pairs.append((disabled[1], "n"))
    return unique(pairs)


def compare(intent, board, config, console_reader):
    if (not isinstance(intent, dict)
            or set(intent) != {"schema", "product", "boards", "require_kconfig", "console"}
            or type(intent["schema"]) is not int or intent["schema"] != 1
            or intent["product"] != "thermal-replay"
            or intent["console"] not in ("required-enabled", "unused")):
        raise ValueError("invalid thermal-replay product intent")
    boards = intent["boards"]
    if (not isinstance(boards, list) or not boards
            or any(not isinstance(item, str) or not re.fullmatch(r"[a-z0-9_]+", item) for item in boards)
            or len(boards) != len(set(boards))
            or board not in boards):
        raise ValueError("board is not an allowed product target")
    required = intent["require_kconfig"]
    if (not isinstance(required, dict) or not required
            or any(not SYMBOL.fullmatch(key) or value not in ("y", "n")
                   for key, value in required.items())):
        raise ValueError("invalid product Kconfig constraints")
    if config.get("CONFIG_BOARD") != json.dumps(board):
        raise ValueError("CONFIG_BOARD conflicts with selected product board")
    resolved = {}
    for key, expected in required.items():
        actual = config.get(key)
        if actual != expected:
            raise ValueError(f"{key} conflicts with product intent: expected {expected}, found {actual}")
        resolved[key] = actual
    console = None
    if intent["console"] == "required-enabled":
        console = console_reader()
        if console["status"] not in ("okay", "ok"):
            raise ValueError("devicetree console conflicts with product intent: node is not enabled")
    return {"schema": 1, "product": intent["product"], "board": board,
            "resolved_kconfig": resolved, "resolved_console": console,
            "result": "SELECTED_BUILD_CONSTRAINTS_MATCH", "physical_execution": "NOT RUN"}


def verified_console(dtb):
    def fdt(*args):
        return subprocess.check_output(["fdtget", *args], text=True, timeout=5).strip()

    path = fdt("-t", "s", str(dtb), "/chosen", "zephyr,console")
    if not NODE_PATH.fullmatch(path):
        raise ValueError("devicetree /chosen/zephyr,console does not name one node")
    # Listing properties first distinguishes a missing status (DT default okay)
    # from a missing node or malformed explicit status.
    props = fdt("-p", str(dtb), path).splitlines()
    status = fdt("-t", "s", str(dtb), path, "status") if "status" in props else "okay"
    return {"path": path, "status": status, "status_origin": "explicit" if "status" in props else "default"}


def inspect(policy, board, configuration, source_tree):
    inputs = {"product": read(policy, 64 * 1024),
              "kconfig": read(configuration, 8 * 1024 * 1024),
              "devicetree": read(source_tree, 8 * 1024 * 1024)}
    intent = json.loads(inputs["product"], object_pairs_hook=unique)
    config = config_values(inputs["kconfig"].decode("utf-8"))
    with tempfile.TemporaryDirectory() as temp:
        dtb = Path(temp, "resolved.dtb")

        def console():
            subprocess.run(["dtc", "-I", "dts", "-O", "dtb", "-o", str(dtb), "-"],
                           input=inputs["devicetree"], check=True, timeout=15, capture_output=True)
            return verified_console(dtb)

        result = compare(intent, board, config, console)
    result["input_sha256"] = {name: hashlib.sha256(value).hexdigest() for name, value in inputs.items()}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("product_intent", type=Path)
    parser.add_argument("board")
    parser.add_argument("resolved_config", type=Path)
    parser.add_argument("resolved_devicetree", type=Path)
    args = parser.parse_args()
    try:
        result = inspect(args.product_intent, args.board, args.resolved_config, args.resolved_devicetree)
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        print(f"product configuration refused: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
