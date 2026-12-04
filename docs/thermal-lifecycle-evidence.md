<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Lifecycle safety-analysis inputs for the host thermal reference

ASR-009 preparation, not a product hazard analysis or a safety allocation. This sample runs the real C controller only; it has no actuator, update authority or physical power control. The simulated demand value is not a determined safe state.

```sh
sh tools/thermal_lifecycle_evidence.sh ./thermal-lifecycle-evidence
```

| Lifecycle | Hypothesis to allocate or exclude in the actual product | Observation, limitation and evidence owner |
| --- | --- | --- |
| Startup | A controller could be invoked before its configuration or first valid measurement is available. | The host fixture exercises not initialized, invalid configuration, absent first sample and the ensuing latch. It records fault and simulated demand. The product integrator must verify startup sequence and independent output behavior on the selected configuration. |
| Reset | Reset could clear diagnostic history or admit stale/duplicate observations after logical time and sequence restart. | The host fixture shows a diagnostic latch survives a later good sample until reinitialization, bad reinitialization refuses operation, and valid reinitialization permits a fresh sequence-zero sample in a new logical session. Epoch authentication, actual stale-data rejection across reset, power/reset independence and restart deadlines are not provided. The product safety and timing owners must allocate and verify them. |
| Update | Inconsistent or incomplete configuration installation could expose unsafe behavior. | No installation path, bootloader or power-interruption exercise is run; invalid host reinitialization is not an update test. The update authority must identify exact states, activation and recovery rules, then provide representative verification. |
| Shutdown | Owner responsibilities might end before a dependent output is retired, or diagnostics might be lost when power is removed. | No ordered shutdown, output retirement, persistence or power cut is modeled. The applicable program must identify the shutdown controller, output/diagnostic contract, required state and independent evidence. |

The retained report contains only exact software source, tool and binary identities plus observed host cases. The accountable program still needs to choose the exact configuration, allocate lifecycle assumptions and hazards to named owners, agree applicable fault responses and time budgets, and independently review required or excluded evidence. This includes updates and shutdown; no pass or exclusion is presumed. ASR-009 remains open.
