# Z01 — Strategy: one foundation for two generations

> **ZARC 2035 | Architecture specification | Design phase.** The single requirements register is [Z12](12-Requirements-Verification.csv) (267 requirements). Implementation and verification are planned for the next phase. See [implementation plan](../IMPLEMENTATION-STATUS.md).

## Mission
ZARC shall provide an open, vendor-neutral, deterministic, secure, observable, interoperable and continuously evolvable real-time software foundation for automotive and intelligent embedded systems, enabling manufacturers and suppliers to reduce total lifecycle costs while maintaining functional safety, cybersecurity, reliability and architectural independence throughout the product lifetime.

## Strategic goal
Make ZARC the preferred open-source real-time platform for OEMs, Tier 1 and Tier 2 suppliers, semiconductor manufacturers and intelligent embedded developers by 2030–2035, while remaining compatible with distributed CAN/CAN FD/LIN ECUs. Preference must be earned through independent comparisons and actual adoption.

| Stakeholder | Outcome | Proof |
|---|---|---|
| OEM | Topology freedom, long-term upgrades and cost control | Legacy and zonal portfolio, lifecycle cost |
| Tier 1 | Reuse across customer programs | Independent component exchange and customer variants |
| Tier 2 | Small intelligent components | Minimal native build and SDK |
| Silicon | Native hardware integration | Two physical MCU vendors, exact support matrix |
| AI and embedded | Optional inference and portable contracts | Bounded reference and benchmarks |
| Quality and assurance | Reviewable evidence | Scoped product acceptance |

## Mission-to-requirement alignment
This is the overarching stakeholder need, not a second normative requirement register. Z12 remains the sole detailed specification. The following mapping identifies representative verification allocations, not additional acceptance criteria.

| Mission property | Representative Z12 allocation |
|---|---|
| Open and vendor-neutral | SUP-016, PL-006, PL-007, PL-012, SUP-018 |
| Deterministic and reliable | SYS-001, RT-002, RT-009, RT-034, SVC-013, ADOPT-049, ADOPT-050 |
| Secure and functionally safe | ASR-001, ASR-002, ASR-003, ASR-004, ASR-028, ADOPT-024, ADOPT-026 |
| Observable with authorized access | SYS-018, PL-024, SVC-028, SVC-029, ASR-029, VER-024 |
| Interoperable across generations | SYS-012, SYS-017, ADOPT-021, ADOPT-022, ADOPT-044 |
| Continuously evolvable across the product lifetime | PL-025, ASR-006, ASR-007, ASR-030, SUP-003, ADOPT-038 |
| Architectural independence | SYS-002, SYS-010, RT-001, PL-002, HOST-012, SUP-011 |
| Measurable total lifecycle cost | VER-017, ADOPT-042, ADOPT-081, ADOPT-082 |

Cost improvement is evaluated only against equivalent functionality, reliability, assurance and support scope. Cost targets never justify reducing allocated safety, cybersecurity, timing or reliability obligations. Product lifetime, maintenance responsibilities and supported migration paths are agreed for each release; vendor neutrality means portable contracts and replaceable admitted providers, not universal hardware support. All outcomes require configuration-specific evidence.

## Competitive approach
Compete on necessary engineering outcomes, not copying AUTOSAR layers. Respect licensed specifications; complement S-CORE, AAOS, Linux and QNX. Target 30% reusable platform effort and 25% lifecycle cost reductions as hypotheses (ADOPT-042); report negative results. VER-017 separates ZARC integration and repeat-verification effort against native Zephyr from the equivalent automotive workflow against a legally accessible AUTOSAR Classic reference. No vendor endorsement or universal compliance. The industry-needs register links stakeholder problems to Z12; under RT-001 and SUP-015 each proposed owned capability is justified against admitted maintained native, upstream and external alternatives across runtime, host, tools and integration. VER-017 also evaluates selected cross-supplier defect isolation, manual effort and change-impact selection correctness. ADOPT-082 records evidence strength, sector and region gaps, and external responsibility. See [industry needs and differentiation](../strategy/INDUSTRY-NEEDS-FREEZE-REVIEW.md).
## Architecture principles
One codebase, one Z12, native Zephyr first. Independently maintained micro-components are not mandatory dynamically loaded microservices. Every selected capability has resource, authority, lifecycle and evidence allocations. Hardware control stays local; management and AI are bounded. Preserve customer IP and avoid mandatory core forks.

## Decision and acceptance policy
Use independent workload, hardware and assurance comparisons against legally accessible automotive platforms. The shared platform does not own OEM domain algorithms, vehicle safety decisions, cloud fleet services or silicon errata. Public roadmaps are design inputs, not supplier commitments. Support for any company or product requires an agreed integration and independently reviewed evidence.

## Global scope and target outcomes
The shared foundation is intended for passenger, commercial, off-highway and intelligent embedded products; sector adapters and assurance scopes are selected, not universal dependencies. OEM, Tier 1, Tier 2, semiconductor and embedded/AI partner evaluation is a portfolio obligation (ADOPT-082). Tier 3 manufacturing and component vendors participate through allocated manufacturing, materials and lifecycle interfaces where relevant. Regional and customer-specific requirements belong to the product allocation (ADOPT-030, SUP-017). The 30% and 25% economic targets are evaluation hypotheses; they are not per-image release thresholds.
