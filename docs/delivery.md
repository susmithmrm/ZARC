# Engineering delivery sequence

| Gate | Deliverable | Exit evidence |
|---|---|---|
| G0 | Allocation and architecture | Approved scope, feasibility, allocations, architecture and risk. |
| G1 | Portable and native lab behavior | Benign execution and allocated lab budget evidence. |
| G2 | Physical portability, lifecycle and SDK | Exact-target portability, recovery and reproducible developer workflow evidence. |
| G3 | Selected host, peer and heterogeneous integration | Applicable protocol, host, isolation and resource evidence. |
| G4 | Scoped assurance and partner review | Applicable safety, cybersecurity and partner review evidence. |
| G5 | Portfolio adoption readiness | Independent adoption evidence and an exact release and support decision. |

The [16 work packages](../requirements/WORK-PACKAGES.csv) allocate every current candidate ID to a design responsibility; see [implementation allocation](../requirements/IMPLEMENTATION-ALLOCATION.csv) for existing candidate paths and open implementation. [Incoming port plan](../requirements/INCOMING-PORT-PLAN.csv) records source changes that need current architecture review. Use the [frozen Z09 gate guidance](https://github.com/zarc-labs/ZARC/blob/c0bd2c392af986df052a8f0bfbf2a965702c7801/docs/architecture/09-Verification-Engineering.md) and each requirement's applicability and verification measure. Evidence and accountable review determine configuration-specific acceptance.

## Workstreams

Composition and package contracts; native platform integration; communication and semantic interoperability; local control and supervision; diagnostics and service; release and recovery; evidence and change impact; virtual and physical validation; security and privacy; governance and supplier participation.

Each workstream must publish concrete interfaces and tests before claiming completion. Prefer existing standard facilities when they satisfy the requirements. Introduce a new mechanism only when a documented gap and comparative evidence justify its maintenance cost.

## Immediate experiment

The thermal function is intentionally small. First execute the host and Zephyr builds, review its contracts and tests, then measure the same function on nominated physical platforms using a benign laboratory load. Physical I/O, watchdog behavior and safe-state design require their own requirements and review before connection. Do not connect this experiment to vehicle actuators.
