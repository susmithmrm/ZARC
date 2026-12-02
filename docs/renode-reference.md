<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Renode candidate

The optional Linux reference runs the common Zephyr Ztest ELF built for stm32f4_disco on the upstream Renode 1.16.0 STM32F4 Discovery platform. The bounded script captures USART2, runs two virtual seconds and quits. The parser requires all four exact logical scenarios and successful completion; host equality does not establish physical timing. Run the new workflow or use `python tools/renode_reference.py RENODE ELF HOST ZEPHYR_COMMIT MANIFEST OUTPUT` with independently reviewed local inputs. See https://github.com/renode/renode/releases/tag/v1.16.0 and https://renode.readthedocs.io/en/latest/host-integration/uart.html. Current CI installs the official pinned release and records its observed digest; review provenance and package integrity separately. No production dependency, physical or qualified results.
