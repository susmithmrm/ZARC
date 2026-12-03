<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Controlled thermal configuration change assurance drill

This is a non-actuating host demonstration for ADOPT-025. It is not a product safety process audit, approved change process, normative ISO 26262 interpretation, or product release gate.

```sh
python tools/thermal_change_audit.py
```

The runner compiles the original portable C thermal controller once, then executes fresh before/after sessions with the same four synthetic inputs and logical clock. It changes only one configuration field, the on threshold from 40000 to 42000 millidegrees C. The expected simulated-demand histories are declared before execution. Evidence records raw outputs, exact source and binary identities, compiler, declared configurations and the generation that changed. An unexpected or missing difference fails the check. No device or actuator is connected.

| Review scope | Fact or action | Proposed role |
| --- | --- | --- |
| Software work product and behavior | Actual host output differs at generation 1; product configuration and application behavior need separate verification. | Configuration and verification owners |
| Hardware and signal assumptions | No sensor/load correlation, output routing or physical configuration was exercised. | Target integrator |
| Timing assumptions | Logical fixture time is not allocated or measured target timing. | Timing and verification owners |
| Independence and common assumptions | Same source, binary and runner; no second method, reviewer allocation or interference evidence. | Product safety and quality owners |
| Program process and decision | Agree the applicable work product set, owners, independence and change record; independently review rerun and scope-specific evidence. | Responsible product program |

The drill's disposition is blocked pending required re-verification even if the host test passes. It neither performs nor clears an actual release decision. A real selected product, agreed work products and assumptions, process audit, appropriate independence, and representative evidence all remain open. See [ZARC's assurance boundaries](assurance.md).
