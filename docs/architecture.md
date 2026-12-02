# System architecture

The [2.0.0 requirements candidate](requirements-v2/Z12.csv) is the proposed development direction. The [work packages](../requirements/WORK-PACKAGES.csv) and [implementation allocation](../requirements/IMPLEMENTATION-ALLOCATION.csv) link it to these design documents. This design is not an accepted realization of the candidate. Published 1.1.0 remains approved until a reviewed successor freeze.

## Purpose and constraints

ZARC shall enable vehicle functions to be assembled, placed, verified and maintained through explicit contracts rather than assumptions about one supplier's stack. The architecture must support both resource-constrained controllers and high-performance computing without requiring identical execution environments.

The kernel owns scheduling, interrupts, memory protection and device facilities. ZARC owns the semantics of function composition, authority, compatibility and evidence. A vehicle integrator owns the actual vehicle hazard analysis, resource allocation, network design and release decision.

## Responsibility map

```mermaid
flowchart TD
  E[Engineering and evidence] --> D[Deployment composition]
  D --> H[High-performance applications]
  D --> L[Local function composition]
  H --> I[Authenticated service boundary]
  I --> L
  L --> R[Native execution and resource ownership]
  R --> P[Physical plant and feedback]
  L --> O[Bounded observation]
  O --> H
  O --> E
  U[Release and recovery authority] --> D
```

| Responsibility | Design rule |
|---|---|
| Function packages | Versioned typed inputs, outputs, state, resource demands and failure semantics. |
| Composition | Resolve ownership, compatibility, placement and resource constraints before deployment. |
| Execution | Use native threads, timers, interrupts and protection; no second scheduler. |
| Physical I/O | One accountable owner per resource; distinguish requested action from observed feedback. |
| Local authority | Validate permitted requests locally; preserve defined behavior during host or network loss. |
| Communication | Select transport per link; preserve units, freshness, ordering and quality. |
| Observation | Bound memory, CPU and disclosure; observation cannot confer command authority. |
| Diagnostics | Correlate fault, configuration and time; separate service access from control access. |
| Release | Verify identity, compatibility, dependencies and recoverability before activation. |
| Assurance | Bind claims to configuration, assumptions, verification and accountable review. |
| Engineering | Use reproducible builds, virtual and physical experiments, change impact and traceability. |

## Placement patterns

| Placement | Function and responsibility |
|---|---|
| Distributed controller | Independent local functions and direct I/O with bounded bus interaction. |
| Domain controller | Related functions share a compute node under explicit resource budgets. |
| Zone controller | Local I/O, power and communications with local fallback responsibilities. |
| Central computer | High-level coordination, services and data processing; no implied right to bypass local authority. |
| Real-time island | Timing-sensitive functions within a heterogeneous device; reset, memory, interrupt and interconnect isolation must be demonstrated. |

A vehicle can combine these placements. The deployment manifest must identify every participating node, function instance, link, resource owner, trust boundary, fault containment region and release dependency. Placement is an engineering decision, not a claim that one topology fits every vehicle.

## Technology decisions

Zephyr is the preferred initial MCU environment. Linux or QNX can host high-performance applications where suitable; their integration and licensing are separate decisions. AUTOSAR Classic, Adaptive, OpenBSW, Eclipse S-CORE and existing supplier components are candidate interoperability peers or implementation choices, not compulsory dependencies. Use native CAN, LIN, Ethernet and IPC facilities; choose protocols such as SOME/IP, DDS or VSS mappings when justified by the vehicle contract. VSS describes signal semantics, not an authorization mechanism.

Use SIL Kit, Renode, openDuT or equivalent facilities when their experiment fidelity is sufficient. Virtual results cannot establish physical timing, electrical behavior or fault containment. No dependency is selected solely for market recognition.

## Function lifecycle

1. Specify intended behavior, units, timing, assumptions and failure response.
2. Resolve a composition against a concrete platform and resource budget.
3. Build and verify with exact dependency and configuration identity.
4. Admit the configuration through independent review appropriate to its risk.
5. Operate with bounded local authority, observation and fault handling.
6. Evaluate changes against affected interfaces, resources, assumptions and evidence.
7. Activate only authorized compatible releases with recovery provisions.
8. Maintain diagnostics, service knowledge, dependency support and retirement records.

## Current implementation boundary

The executable thermal experiment implements only a single-owner, in-memory function with explicit sample quality, age, sequence, hysteresis and latched fault handling. It has no network command path, physical actuator, scheduler, update service or security mechanism. The remaining responsibilities require implementation and evidence.
