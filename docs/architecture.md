# Architecture

## Design intent

ZARC addresses engineering fragmentation across vehicle functions, processors, suppliers and lifecycle stages through explicit contracts and comparable evidence. The operating system retains scheduling, interrupts, memory protection and devices. ZARC defines composition, semantics, ownership and verification obligations; the vehicle integrator owns product hazards, allocated resources, network design and release decisions.

```mermaid
flowchart TD
  N[Needs and requirements] --> C[Composition and interface contracts]
  C --> F[Portable function logic]
  F --> E[Native execution]
  F --> V[Virtual ECU experiments]
  E --> O[Bounded observation]
  V --> O
  O --> A[Evidence and engineering review]
  A --> N
  P[Physical verification - open] -.-> A
```

## Current executable architecture

| Component | Source | Current boundary |
|---|---|---|
| Portable function | [src/control.c](../src/control.c), [public header](../include/zarc/control.h) | Single-owner thermal reference, no physical output |
| Composition | [tools/compose.py](../tools/compose.py) | Typed, exact-version, single-node plan; admission none |
| Native and virtual execution | [ports/zephyr](../ports/zephyr/README.md), [reference laboratory](reference-lab.md) | Shared logical fixture; provider-specific identity retained |
| Seeded scenarios and epochs | [seeded reference](seeded-epoch.md) | Deterministic host stimuli and explicitly admitted local observation sessions |
| Observation | [recording](recording-stream.md), [3D](twin-reference.md), [running reference](live-reference.md) | Read-only local synthetic observations |
| Plant and semantics | [plant](plant-reference.md), [VSS](vss-mapping.md), [provider runtime](provider-runtime.md) | Narrow numerical and semantic reference candidates |
| Logical coordination | [incident and coordination](incident-coordination.md) | Explicit readiness and epoch contracts; synthetic participants |
| Evidence exchange | [scoped evidence](scoped-evidence.md) | Digest/scope checks, declared decisions and synthetic correlation |
| Evidence | [provider inventory](provider-inventory.md), [engineering tools](parallel-engineering.md) | Comparable scoped artifacts, not automatic acceptance |

## Deployment patterns and design rules

Distributed, domain, zonal, central and heterogeneous real-time-island placements are design options, not proven configurations. Each must allocate function instances, nodes, links, exclusive resource owners, trust boundaries, fault containment, dependencies and recovery. Local authority is independent of observation and higher-level coordination. State ownership, freshness, ordering, units, failure behavior, deadlines and resource bounds must be explicit.

Zephyr is the embedded reference. Linux and QNX are possible high-performance hosts subject to admission. AUTOSAR Classic/Adaptive, OpenBSW, Eclipse S-CORE and existing supplier systems are potential interoperability peers, not required dependencies. Choose native CAN, LIN, Ethernet or IPC and appropriate protocols (for example SOME/IP or DDS) per concrete contract. VSS expresses semantics, not authorization.

## Lifecycle

Specify behavior and assumptions; resolve composition; build with exact dependency identity; verify against allocated criteria; admit only with accountable review; operate within defined authority; assess changes; activate compatible recoverable releases; maintain and retire responsibly.

The [requirements candidate](requirements-v2/Z12.csv) and [work packages](../requirements/WORK-PACKAGES.csv) define proposed development obligations. Published 1.1.0 remains approved. Physical I/O, network command authority, production update and security services, independent hardware timing, heterogeneous isolation and product qualification are not established by this architecture.
