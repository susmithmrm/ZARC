<!-- SPDX-License-Identifier: MIT -->
# Engineering demonstration case studies

These are bounded reference investigations, not production deployments or evidence of comparative commercial benefit. A published recording or successful workflow supports only its stated experiment and exact source revision.

## Case A — one controller, multiple virtual environments

**Problem.** Integration teams need to reproduce software behavior across different execution environments without substituting a second controller or inferring physical equivalence.

**Experiment.** The portable thermal C reference consumes four fixed logical stimulus sequences: nominal, stale, invalid and duplicate. Each environment retains its own runtime and binary identity. A fixed independent oracle checks inputs, demand and fault outputs; the combined provider workflow compares actual same-revision recordings.

**Reproduce.** Follow the [reference laboratory](reference-lab.md) and [combined provider workflow](combined-provider.md). Open the portal evidence page for its published checkout; missing providers are explicit. Use the original artifacts for independent review.

**Limit.** Logical-time agreement is not a measurement of ECU latency, physical bus behavior or plant fidelity.

## Case B — observation and closed-loop reasoning

**Problem.** Engineers need to distinguish actual execution, finite replay, illustrative geometry and inferred plant behavior.

**Experiment.** Observe real host or Zephyr native_sim reference frames in the existing browser twin. The Chrono/controller loop separately couples the original C function with a real upstream numerical model for a narrow synthetic thermal experiment. The recorded browser mode is immutable; local live mode is read-only and has no physical authority.

**Reproduce.** Use [native twin stream](native-twin-stream.md), [recorded twin](twin-reference.md), [running observation](live-reference.md) and [Chrono feedback experiment](chrono-controller-loop.md). Inspect input quality, timestamps, sequence, demand and fault independently of geometry.

**Limit.** Illustrative geometry and synthetic plant results do not establish physical correlation or product control.

## Case C — diagnosed observations and lifecycle coordination

**Problem.** A communication or input quality issue must not silently become a valid observation.

**Experiment.** The diagnostic observation policy, ordered epochs, service lifecycle and observation-link fixtures expose distinct status and bounded failure behavior. The zonal resolver verifies declared ownership, exact route contracts and wake dependencies.

**Reproduce.** Read [diagnostic observation](diagnostic-observation.md), [observation links](observation-link.md), [service lifecycle](service-lifecycle.md) and [zonal graph](zonal-graph.md). Use the portal configuration presets to inspect resolved standalone and distributed synthetic inventories.

**Limit.** Synthetic ownership is not extracted wiring or deployment admission; independent acceptance remains open.

## Case D — two-vendor portability without physical claims

**Problem.** Native builds must retain identity rather than hiding platform-specific inputs behind a generic abstraction.

**Experiment.** The nominated ST and NXP boards compile the shared reference using Zephyr. Build facts include board, exact configuration, ELF identity and generated devicetree facts.

**Reproduce.** See [physical build candidates](physical-build-candidates.md) and [native build facts](native-build-facts.md).

**Limit.** Build-only evidence is not flashing, electrical verification, timing or physical execution. Do not connect real vehicle actuators.

## Comparative research protocol

Use the [evaluation plan](evaluation.md), define matched tasks and baselines before measurement, retain exact inputs and uncertainties, and distinguish host-process observations from physical measures. Report missing evidence rather than claiming an improvement percentage. No case above establishes independent customer endorsement or production qualification.
