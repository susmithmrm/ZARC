# Comparative evaluation

The objective is measurable improvement in lifecycle engineering, not a universal ranking of unrelated products.

| Baseline family | Comparable experiment |
|---|---|
| Zephyr alone; OpenBSW; AUTOSAR Classic | Equivalent bounded MCU function, communication and integration effort. |
| AUTOSAR Adaptive; S-CORE; SOAFEE-based systems | Equivalent service deployment and coordination workload on comparable compute. |
| COVESA VSS; KUKSA; DDS; SOME/IP | Equivalent semantic mapping and transport workload with the same quality and authorization assumptions. |
| SIL Kit; Renode; openDuT | Equivalent virtual experiment setup, fidelity and repeatability. |
| OEM and supplier platforms | Publicly reproducible or partner-authorized workloads only; unknown proprietary measurements remain unknown. |

Use identical functional behavior, comparable compiler settings, hardware, traffic, instrumentation and safety assumptions. Include integration work, not only microbenchmarks. Publish revisions, scripts, raw measurements, variance, failed trials and limitations. Do not treat simulated timing as hardware timing.

For the first public portfolio benchmark under ZARC-VER-017, use a pinned native Zephyr workflow to isolate ZARC integration and repeat-verification effort. Separately compare the selected automotive workflow against a pinned, legally accessible AUTOSAR Classic reference at equivalent functionality, workload and assurance scope. Record exact versions, configuration, participant roles, manual steps, effort, uncertainty, and unavailable or negative results. Leave a comparison open when equivalence or lawful access is unresolved and identify the missing inputs.

The [2.0.0 candidate](requirements-v2/Z12.csv) TEC-002, TEC-006, ENG-008 and ENG-027 additionally distinguish alternatives, manual diagnosis/reverification effort, change-impact selection correctness and effort attributable to ZARC versus external providers. Initial improvement targets below are research hypotheses, not a normative release threshold. Keep missing or non-equivalent data open.

## Experiment portfolio

- Portable function: move one reviewed component between two MCU families; count changed source, integration hours, memory and verification work.
- Local authority: measure deadline and response distributions under link loss and competing workloads on physical hardware.
- Composition: integrate independently supplied functions; measure incompatibilities detected before execution and engineering time.
- Lifecycle: change one function and one platform dependency; measure justified evidence reuse and required regression work.
- Recovery: evaluate interruption and incompatible release scenarios using a controlled laboratory setup.
- Fleet maintenance: compare diagnostic effort and release preparation with equivalent access and privacy constraints.

## Initial research targets

The following are proposed targets, not results: 30% less integration effort, 50% less function-specific porting effort and 30% less repeated verification effort where reuse is justified. On the nominated laboratory workload, require zero observed deadline misses during a 24-hour run, at least 20% RAM and flash headroom, and documented worst-case analysis appropriate to the configuration. Zero observed misses does not prove a hard bound.

Record baseline measurements before declaring improvement. Reject any optimization that violates the agreed functional, safety, security or recovery constraints. Where comparison data are unavailable, report the gap rather than assigning a score.
