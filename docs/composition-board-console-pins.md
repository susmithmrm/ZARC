<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Resolved board console pin evidence

PL-004 preparation for the existing benign thermal replay build. This checker reads the two verified build-only bundles from the existing Zephyr builder. It compiles each retained resolved DTS to a diagnostic DTB and verifies the default pinctrl references actually resolve to the expected nodes and mux encodings. It checks the selected console binding, serial/pinctrl/driver Kconfig, and nonempty allocations of the expected native driver object in the same build’s linker map. These are configuration facts, not electrical or approval evidence.

| Target | Selected console | Default pinctrl evidence |
|---|---|---|
| nucleo_f446re | USART2 / Zephyr STM32 UART driver | DTS labels usart2_tx_pa2 and usart2_rx_pa3; encoded cells 0x47 and 0x67 |
| frdm_k64f | UART0 / Zephyr MCUX UART driver | DTS uart0_default group0; encoded cells 0x14000300 and 0x14400300 |

    python tools/board_console_pin_evidence.py BOARD_BUNDLES EXACT_SOURCE_COMMIT

The [evidence workflow](../.github/workflows/board-console-pin-evidence.yml) reuses the established builder and retains the scope/identity checks and resolved configuration report. It does not configure or use the consoles on physical boards. The retained mux values are vendor-encoded configuration cells, not universally numbered pins or proof of connector wiring. Board and fixture schematic review, electrical checks, explicit resource ownership, other pins/driver allocation, and independent approval stay open.
