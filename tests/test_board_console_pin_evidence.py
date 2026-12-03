# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from board_console_pin_evidence import DEFINITIONS, pin_selection


class ConsoleSelection(unittest.TestCase):
    def configured(self, board):
        spec = DEFINITIONS[board]
        console = spec["path"]
        nodes = {
            ("s", "/chosen", "zephyr,console"): console,
            ("s", console, "compatible"): " ".join(sorted(spec["compatible"])),
            ("s", console, "status"): "okay", ("s", console, "pinctrl-names"): "default",
            ("u", console, "current-speed"): "115200",
        }
        cfg = "\n".join(f"{key}=y" for key in ("CONFIG_SERIAL", "CONFIG_UART_CONSOLE", "CONFIG_PINCTRL", spec["driver"]))
        handles = []
        for n, (label, child, cells) in enumerate(spec["pins"], start=1):
            pin = "/pinctrl/" + label
            handles.append(hex(n))
            nodes["s", "/__symbols__", label] = pin
            nodes["x", pin, "phandle"] = hex(n)
            nodes["x", pin + child, "pinmux"] = " ".join(map(hex, cells))
        nodes["x", console, "pinctrl-0"] = " ".join(handles)
        linked = f"    0x1234   0x10 zephyr/drivers/serial/libdrivers__serial.a({spec['object']})\n"
        return nodes, cfg, linked

    def test_scoped_pins_for_both_selected_targets(self):
        for board in DEFINITIONS:
            nodes, cfg, linked = self.configured(board)
            result = pin_selection(board, lambda *keys: nodes[keys], cfg, linked)
            self.assertEqual(result["console"], DEFINITIONS[board]["path"])
            self.assertEqual(sum(len(pin["pinmux_cells_hex"]) for pin in result["default_pinctrl"]), 2)

    def test_wrong_binding_and_missing_driver_refuse(self):
        board = "nucleo_f446re"
        nodes, cfg, linked = self.configured(board)
        with self.assertRaisesRegex(ValueError, "nonempty linker"):
            pin_selection(board, lambda *key: nodes[key], cfg, linked.replace("0x10", "0x0"))
        with self.assertRaisesRegex(ValueError, "driver Kconfig"):
            pin_selection(board, lambda *key: nodes[key], cfg.replace("CONFIG_UART_STM32=y", ""), linked)
        nodes["x", DEFINITIONS[board]["path"], "pinctrl-0"] = "0x2 0x1"
        with self.assertRaisesRegex(ValueError, "pinctrl links"):
            pin_selection(board, lambda *key: nodes[key], cfg, linked)


if __name__ == "__main__":
    unittest.main()
