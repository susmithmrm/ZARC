<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Renode virtual MCU reference

The optional Linux experiment runs the common Zephyr Ztest ELF for stm32f4_disco using the upstream [Renode 1.16.0](https://github.com/renode/renode/releases/tag/v1.16.0) STM32F4 Discovery platform. The bounded virtual run captures USART2, runs two virtual seconds and exits. All four logical scenarios and a successful completion marker are required.

Use the [dedicated workflow](../.github/workflows/renode-reference.yml) or independently reviewed local inputs:

    python tools/renode_reference.py RENODE ELF HOST ZEPHYR_COMMIT MANIFEST OUTPUT

Retain platform, executable, source and manifest identity, official package observed digest, UART logs and comparison results. Consult [Renode UART integration](https://renode.readthedocs.io/en/latest/host-integration/uart.html). Check provenance and package integrity separately. Compare the same revision through [provider evidence inventory](provider-inventory.md).

Exact logical host agreement does not establish physical timing, full device behavior or product qualification. No production dependency or hardware acceptance is claimed.
