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

## ADOPT-074 — isolated domain pack fixtures

The desktop SDK test independently compiles and executes three synthetic pack variants using the unchanged composition core and the same read-only service/provider contract. Only the application fixture translation unit selects the pack via `ZARC_SDK_DOMAIN_PACK`; generic core, service and provider objects receive identical inputs. The build selection is not an embedded production configuration.

| Pack | Build selector | Synthetic observation | Dependencies and exclusions |
| --- | --- | --- | --- |
| Body | 1 | Binary indicator state (0/1) | Common core + virtual provider; no lamp actuation or vehicle I/O |
| Sensor | 2 | Signed synthetic sample (-100/100) | Same core/provider; no physical sensor, scaling or calibration claim |
| Thermal supervision | 3 | Synthetic temperature-like values (-40/120) | Same core/provider; no thermal control, units, safety threshold or actuator |

Each variant checks selected service identity, two observations, provider unavailability and lifecycle stop. The host test also rejects unknown pack selection. All numbers are fixture inputs, not approved operational bounds. Native SDK lifecycle testing is unchanged. Actual domain behavior, selected native providers, allocation and independent build review remain OPEN.

## CON-028 — coherent observation group candidate

The isolated service sample also exposes a separate fixed two-member observation group. It has a single serialized owner, caller-supplied epoch and generation identities, and no physical authority. Membership indices are synthetic; the owner rejects old epochs/generations and invalid indices. A new generation discards prior partial/complete data; a duplicate invalidates the current generation. Only both valid observations of the same generation are readable. A stale, fault or unknown member never yields a valid group. Reads clear output on failure. Explicitly increasing the epoch clears all retained state; generation and epoch never implicitly wrap.

Host and native SDK selftests exercise interleaved arrivals, missing members, stale generations, duplicate invalidation, unavailable quality, reset and maximum generation. Interleaving is serialized test scheduling, not proof of actual concurrent producer synchronization. Product member ownership, producer/consumer concurrency, native handoff, timing/freshness and admission remain OPEN.

## Isolated diagnostic, network and time policies

These additional application-local fixtures consume declared observations only. They are not integrated into the retained runtime, do not issue commands, and use no real network, persistent storage, actuator or synchronized clock.

- SVC-025: two consecutive valid fault observations qualify a synthetic event. Disabled qualification, unknown/fault/stale quality, or a fresh epoch resets qualification to unknown. Optional recording is independent of observed quality and qualification; mandatory evidence counters remain independent of recording and enable toggles. Counters saturate and are not persistent logs.
- SVC-026: fixed two-event mask reports availability only when all selected events are fresh, enabled, valid and clear. A fresh qualified event yields inhibited, a pending or unavailable event yields unknown unless another selected event inhibits. Unselected events cannot affect this observation. Availability is not authority to execute.
- SVC-019: explicit per-network observed mode and two synthetic wake-reason bits; duplicate/old sequence is rejected, distinct repeated and simultaneous reasons counted, unavailable mode clears current reasons, newer epoch resets state. Separate observation contexts remain independent.
- ADOPT-014: separate local monotonic tick, remote reported tick, explicit synchronization state, epoch/sequence and uncertainty. Reads return only the recorded remote timestamp within declared local age and uncertainty; loss or invalidity yields no timestamp. No clock adjustment, extrapolation or accuracy measurement is performed.

Host and native selftests exercise positive and negative boundaries. The numeric limits, mode/event matrix, timebase and ownership assumptions are synthetic; selected native providers, actual policy allocations, independent interoperation, timing and physical qualification remain OPEN.
