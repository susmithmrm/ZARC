# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from gpio_provider_evidence import configuration, selected, verify_virtual


class ProviderScope(unittest.TestCase):
    def test_build_provider_and_no_fallback(self):
        app = Path("/app")
        row = lambda f: {"file": f, "directory": str(app)}
        common, virtual, board = map(row, ("sampling.c", "provider_virtual.c", "provider_board.c"))
        self.assertEqual(selected([common, board], app, "board"), ["provider_board.c", "sampling.c"])
        self.assertEqual(selected([common, virtual], app, "virtual"), ["provider_virtual.c", "sampling.c"])
        for bad in ([common, board, virtual], [common, virtual], [common, board, board], [common]):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "wrong app"):
                selected(bad, app, "board")

    def test_config_exclusion(self):
        base = "CONFIG_GPIO=y\n"
        configuration(base, "board")
        virtual = base + "CONFIG_GPIO_EMUL=y\nCONFIG_ZTEST=y\n"
        configuration(virtual, "virtual")
        for text, profile in ((base, "virtual"), (virtual, "board")):
            with self.assertRaises(ValueError):
                configuration(text, profile)

    def test_require_exact_provenance(self):
        valid = "Boot\nZARC_GPIO_SAMPLE SIMULATED 0\nZARC_GPIO_SAMPLE SIMULATED 1\nPASS\n"
        self.assertEqual(verify_virtual(valid), [0, 1])
        for bad in (valid.replace("SIMULATED", "BOARD_INPUT"), valid + "ZARC_GPIO_SAMPLE SIMULATED 1\n",
                    valid.replace("SIMULATED 0", "SIMULATED 1")):
            with self.assertRaises(ValueError):
                verify_virtual(bad)


if __name__ == "__main__":
    unittest.main()
