# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Extract scoped console-driver and default pinctrl facts from retained board builds."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import tempfile

from build_provenance_manifest import BOARDS, COMMIT, content_digests, need, text

UPSTREAM = "413b789deb391d3a37d06b463288a5fe765ee57e"
DEFINITIONS = {
    "nucleo_f446re": {
        "path": "/soc/serial@40004400", "compatible": {"st,stm32-usart", "st,stm32-uart"},
        "driver": "CONFIG_UART_STM32", "object": "uart_stm32.c.obj",
        "pins": (("usart2_tx_pa2", "", [0x47]), ("usart2_rx_pa3", "", [0x67])),
    },
    "frdm_k64f": {
        "path": "/soc/uart@4006a000", "compatible": {"nxp,kinetis-uart"},
        "driver": "CONFIG_UART_MCUX", "object": "uart_mcux.c.obj",
        "pins": (("uart0_default", "/group0", [0x14000300, 0x14400300]),),
    },
}


def pin_selection(board, read, configuration, link_map):
    reference = DEFINITIONS[board]
    console = read("s", "/chosen", "zephyr,console")
    need(console == reference["path"], "chosen console path differs from selected reference")
    compatible = read("s", console, "compatible").split()
    need(set(compatible) == reference["compatible"] and read("s", console, "status") == "okay",
         "console compatible or enabled state differs")
    needs = {"CONFIG_SERIAL", "CONFIG_UART_CONSOLE", "CONFIG_PINCTRL", reference["driver"]}
    need(all(key + "=y" in configuration.splitlines() for key in needs), "missing resolved driver Kconfig")
    need(read("s", console, "pinctrl-names").split() == ["default"], "unexpected pinctrl state")
    speed = int(read("u", console, "current-speed"))
    need(speed == 115200, "changed reference console speed")
    groups, expected_handles = [], []
    for label, child, expected in reference["pins"]:
        pin = read("s", "/__symbols__", label)
        need(pin.startswith("/") and pin.rsplit("/", 1)[-1] == label, "missing expected pinctrl label")
        handle = int(read("x", pin, "phandle"), 16)
        raw_cells = [int(value, 16) for value in read("x", pin + child, "pinmux").split()]
        need(handle > 0 and handle not in expected_handles and raw_cells == expected, "different pinmux allocation")
        expected_handles.append(handle)
        groups.append({"label": label, "path": pin + child, "phandle": handle,
                       "pinmux_cells_hex": [hex(value) for value in raw_cells]})
    configured = [int(value, 16) for value in read("x", console, "pinctrl-0").split()]
    need(configured == expected_handles, "default pinctrl links do not select expected labels")
    escaped = re.escape("zephyr/drivers/serial/libdrivers__serial.a(" + reference["object"] + ")")
    matches = re.findall(r"^\s+(0x[0-9a-fA-F]+)\s+(0x[0-9a-fA-F]+) " + escaped + r"\s*$",
                         link_map, flags=re.MULTILINE)
    nonempty = [dict(address=address, size=size) for address, size in matches
                if int(address, 16) > 0 and int(size, 16) > 0]
    need(bool(nonempty), "driver not found in a nonempty linker allocation")
    return {"selected_devicetree_consumer": "/chosen/zephyr,console",
            "console": console, "compatible": compatible, "current_speed": speed,
            "resolved_kconfig": sorted(needs), "driver_object": reference["object"],
            "driver_link_map_matches": nonempty, "default_pinctrl": groups}


def inspect(folder, board, revision):
    hashes = content_digests(folder)
    need(text(folder / "board.txt").strip() == board and text(folder / "zarc-commit.txt").strip() == revision
         and text(folder / "zephyr-commit.txt").strip() == UPSTREAM
         and text(folder / "disposition.txt").strip() == "BUILD_ONLY; PHYSICAL_EXECUTION_NOT_RUN; NO_QUALIFICATION",
         "scope or exact build identity mismatch")
    with tempfile.TemporaryDirectory() as temp:
        dtb = Path(temp, "resolved.dtb")
        subprocess.run(["dtc", "-@", "-I", "dts", "-O", "dtb", "-o", str(dtb), str(folder / "zephyr.dts")],
                       check=True, capture_output=True, timeout=15)

        def read(kind, node, key):
            return subprocess.check_output(["fdtget", "-t", kind, str(dtb), node, key],
                                           text=True, timeout=5).strip()

        scoped = pin_selection(board, read, text(folder / ".config"), text(folder / "zephyr.map", 16 * 1024 * 1024))
    return {"board": board, "build_only": True, **scoped,
            "artifact_sha256": {name: hashes[name] for name in
                                 (".config", "zephyr.dts", "zephyr.map", "zephyr.elf", "zephyr-frozen.yml")}}


def compare(root, revision):
    need(COMMIT.fullmatch(revision) is not None, "invalid source revision")
    reports = [inspect(root / ("build-only-" + board), board, revision) for board in BOARDS]
    a, b = [item["artifact_sha256"] for item in reports]
    need(a["zephyr-frozen.yml"] == b["zephyr-frozen.yml"] and a["zephyr.elf"] != b["zephyr.elf"],
         "expected common upstream manifest and separate ELF outputs")
    return {"schema": 1, "source_commit": revision, "zephyr_commit": UPSTREAM,
            "scope": "UART_CONSOLE_RESOLVED_BUILD_ONLY", "boards": reports,
            "schematic_and_electrical_wiring": "OPEN", "resource_ownership": "OPEN",
            "independent_review": "OPEN", "physical_execution": "NOT RUN"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board_bundles", type=Path)
    parser.add_argument("source_commit")
    args = parser.parse_args()
    print(json.dumps(compare(args.board_bundles.resolve(), args.source_commit), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
