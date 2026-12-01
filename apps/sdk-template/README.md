# Candidate SDK service and provider template

Copyright (c) 2026 Susmith Manalil Radhakrishnan. SPDX-License-Identifier: MIT.

This is an isolated benign engineering sample for ADOPT-037 using the existing public composition contract. It does not modify the generic runtime, add a new kernel/provider abstraction, select a product service or authorize physical effects. The values are synthetic. No independent developer, production SDK or accepted native configuration is asserted.

## Layout and use

- `service.h` / `service.c`: caller-owned service context, lifecycle callbacks and typed read-only observation. Register with a unique allocated service ID. The composition owner serializes all calls; contexts outlive the composition. No dynamic allocation, retained readings or background work.
- `virtual_provider.c`: deterministic synthetic provider. Replace only this application-owned provider for a selected use case, after obtaining the required native device and timing allocation. For a real Zephyr sensor, review the existing `platform/zephyr/adapters/sensor_sample.c` and native devicetree/driver contracts. Do not copy native mechanisms into the generic core.
- `selftest.c`: checks lifecycle, missing provider, wrong service identity, unavailable read, optional-provider degradation and independent required-service access.
- `platform/zephyr/sdk-template`: standalone native Zephyr Ztest application. The same source is compiled separately from the unchanged public composition unit. The existing native workflow discovers this test under `platform/zephyr`.

From the repository root, with Python and a GCC-compatible C17 compiler:

```sh
python tests/sdk_template_test.py
```

From an existing Zephyr v4.2.0 west workspace with the host toolchain and native_sim prerequisites configured as in `.github/workflows/zephyr.yml`:

```sh
west twister -T /path/to/ZARC/platform/zephyr/sdk-template -p native_sim/native/64 --inline-logs -O /path/to/output
```

Use the exact source revision and resolved Zephyr/toolchain inputs for each run. Archive raw test and build results using the existing native CI evidence workflow. A successful self-authored test remains candidate evidence only. Independent developer reproduction, allocated versioned interfaces, timing/resources, physical providers and accountable configuration review remain open.

## Design and verification scope

The sample advances vendor-neutral composition and native tooling reuse without modifying the retained core, requiring AI/cloud/host in embedded images, or introducing new actuation, security or storage authority. Sole-owner bounded callbacks are the existing design assumption; actual timing, resource measurements, independent review, lifecycle admission and customer-specific compatibility remain OPEN. The example is not a proposed alternative requirement baseline or a released ABI. See WP01/WP06 and AGENTS.md.
