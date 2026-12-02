<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Evaluation strategy

ZARC's objective is measurable reduction of engineering effort without reducing functional, timing, safety, security or recovery obligations. Compare equivalent work, not unrelated product feature counts.

| Baseline | Workload |
|---|---|
| Zephyr alone, OpenBSW, AUTOSAR Classic | Equivalent bounded MCU function and integration |
| AUTOSAR Adaptive, S-CORE, SOAFEE-based systems | Equivalent service deployment and coordination |
| COVESA VSS, KUKSA, DDS, SOME/IP | Equivalent semantic/transport workload and quality/authority assumptions |
| SIL Kit, Renode, openDuT | Equivalent virtual experiment setup, repeatability and fidelity |
| OEM/supplier platforms | Public reproducible or explicitly authorized workloads |

For ZARC-VER-017, establish a pinned native Zephyr baseline and separately a lawful equivalent AUTOSAR Classic reference. Match functionality, compiler settings, hardware, traffic, instrumentation, roles and assurance scope. Record revisions, scripts, effort, raw results, failed trials, variance, uncertainty and unavailable comparisons. The candidate TEC-002, TEC-006, ENG-008 and ENG-027 distinguish alternatives, diagnosis/reverification effort, impact-selection correctness and ZARC-attributable versus provider-attributable effort.

## Experiment portfolio

Measure component portability across MCU families, deadline behavior during link loss and competing workloads, independent supplier integration, lifecycle changes and justified evidence reuse, controlled recovery, and fleet diagnostic/release effort. The physical and lifecycle experiments remain open.

Earlier research hypotheses were 30% less integration effort, 50% less function-specific porting effort and 30% less repeated verification effort where reuse is justified; for a nominated workload, zero observed misses over 24 hours and at least 20% RAM/flash headroom with suitable worst-case analysis. These are exploratory targets, not results or normative thresholds. Zero observed misses does not prove a hard bound.

Publish only comparable evidence. Missing or non-equivalent results remain open; no competitive ranking or qualification is implied.
