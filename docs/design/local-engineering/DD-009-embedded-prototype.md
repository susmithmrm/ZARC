# DD-009 — Future embedded prototype configuration

Status: Draft, planning only. **No hardware, platform or experiment is approved.**
This document records a candidate configuration so that the H0 work can be assessed
against a possible next increment. It does not authorise procurement or implementation.

## 1. Entry conditions

All of the following must hold before any LAB work begins:

1. Independent architecture review completed and findings dispositioned (DD-010).
2. Architecture approved with a recorded identity.
3. H0 findings reviewed; no unresolved blocker in inspection, validation, impact or
   disclosure.
4. Hardware admission: target board, debug probe, measurement equipment and their
   licences reviewed.
5. Budget and owner named for the laboratory configuration.

Until then, this document has no implementation status.

## 2. Candidate laboratory configuration

| Element | Candidate | Purpose | Approval |
| --- | --- | --- | --- |
| ECU board | STM32H743ZI Nucleo-144, or an equivalent Zephyr-supported board | native runtime, memory and peripheral experiments | NOT APPROVED |
| RTOS | Zephyr, pinned to a reviewed release | native scheduling and device model | NOT APPROVED |
| Sensor input | low-voltage sensor or signal generator | benign input for contract and timing tests | NOT APPROVED |
| Output | low-voltage indicator or logic-level output only | observable behaviour without a safety-critical actuator | NOT APPROVED |
| Timing measurement | logic analyser (≥8 channels, ≥24 MHz) | independent deadline and jitter observation | NOT APPROVED |
| Host | Linux host for build, flashing and collection | toolchain and evidence capture | NOT APPROVED |
| CAN FD interface | USB-CAN FD adapter | later peer communication | NOT APPROVED, later phase |

No real vehicle, traction battery, high-voltage circuit or safety-critical actuator is
part of this configuration.

## 3. Experiments

These correspond to the architecture's post-approval feasibility experiments.

| Experiment | Objective | Measurement | Success evidence |
| --- | --- | --- | --- |
| FE-004 | Native Zephyr boot and deadline measurement | boot time; periodic task period and jitter | boot log plus logic-analyser capture |
| FE-005 | Typed contract round-trip and codec overhead | encode/decode time, bytes, allocation | host and target measurements, codec report |
| FE-006 | Evidence generation and offline verification | record produced on target, verified on host | target evidence record plus verifier result |

Each experiment produces a record with target identity, build provenance, tool
versions, raw captures and stated limitations. A simulated or host result is labelled
`SIL` or `SYNTHETIC_HOST`; only a measured target result is `PHYSICAL`.

## 4. Frozen performance constraints to be demonstrated

| Constraint | Requirement | Threshold | Status |
| --- | --- | --- | --- |
| Local task deadline | ZARC-RT-010 | 10 ms | target; not measured |
| Deadline observation period | ZARC-RT-010/011 | 24 hours with zero observed misses | target; not measured |
| Flash and RAM headroom | ZARC-RT-012 | ≥20% | target; not measured |
| Nominal queue occupancy | ZARC-RT-013 | under 80% | target; not measured |

These are requirements, not results. H0 provides no timing evidence.

## 5. Proposed package layout (not created)

If approved, the LAB increment would add:

```
runtime/        contract and service infrastructure
platforms/      Zephyr board integration
providers/      transport and simulation providers
profiles/       supported profile configurations
examples/       minimal reference applications
demonstration/  physical and virtual demonstrator
```

Directories would be created only when they contain reviewed work.

## 6. Risks

| Risk | Impact | Mitigation |
| --- | --- | --- |
| Architecture changes after H0 | rework of contracts and evidence format | keep H0 data model versioned and package-verifiable |
| Board or Zephyr support gaps | experiment delay | confirm support and licences before purchase |
| Measurement ambiguity | unusable timing evidence | independent logic-analyser capture and pinned toolchain |
| Scope creep into a product claim | false external impression | keep C0 declaration, labels and limitations explicit |

## 7. Explicit non-claims

- No hardware has been selected, purchased or tested.
- No performance number in this document is a measurement.
- Nothing here constitutes architecture approval, safety approval or product readiness.
- The demonstrator is a laboratory reference, not a vehicle component.
