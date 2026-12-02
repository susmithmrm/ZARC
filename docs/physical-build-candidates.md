# Physical target preparation: build-only candidates

The following boards are nominated for initial benign MCU portability work under
ZARC-PL-006. This choice is proposed, not an approved production hardware allocation.

| Board | Silicon vendor | Architecture |
|---|---|---|
| nucleo_f446re | STMicroelectronics | Arm Cortex-M4 |
| frdm_k64f | NXP | Arm Cortex-M4 |

Both use the same portable control function and shared logical scenarios from the current
Zephyr replay application. The CI matrix uses upstream Zephyr 4.2.0 and SDK 0.17.2,
with no ZARC-specific scheduler or board driver. Each successful build records the
resolved west manifest, board identity, exact ZARC commit, common source blob identities,
ELF and configuration, compiler version, map, devicetree and hashes.
There is no hardware flashing in this CI workflow.

A compile result is not a physical run, measured timing, power, interface validation,
two-vendor physical conformance or production admission. The two nominated boards
also share an ISA; an additional ISA remains a separate requirement evaluation.
Only after a responsible lab owner reviews the bench and equipment, acquires the exact
boards, records their revisions, approves fixture conditions and executes the common
reference can the physical evidence be assessed. Follow the review-readiness package.
Do not connect the reference to vehicle actuators.

Reference board documentation:
- https://docs.zephyrproject.org/latest/boards/st/nucleo_f446re/doc/index.html
- https://docs.zephyrproject.org/latest/boards/nxp/frdm_k64f/doc/index.html

All hardware execution and independent acceptance remain NOT RUN/OPEN.
