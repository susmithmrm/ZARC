<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Resolved build configuration gate

PL-009 preparation: the thermal replay product explicitly selects its candidate boards, two required Kconfig values and an enabled devicetree console. The two-vendor Zephyr build workflow runs this gate against the generated `.config` and `zephyr.dts` before uploading build-only evidence:

    python tools/composition_config_gate.py examples/thermal/product-config.json BOARD .config zephyr.dts

The gate compares effective values rather than requested overlays, refuses conflicts or ambiguous configuration, resolves the chosen console via the device tree compiler, and retains the actual values and input hashes. The conflicting fixture checks board and Kconfig mismatches plus a disabled or absent chosen console. Each board job also verifies a conflicting product intent is refused against its own generated inputs. The generated JSON is retained as `product-config-evidence.json` in each board archive.

This check covers the selected replay constraints only. It does not attest physical console wiring, define a complete product schema, select an approved target or establish formal admission or verification.
