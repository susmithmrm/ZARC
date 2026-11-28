# Z14 — Architecture review and admission plan

## Purpose
The [Z01 mission](01-Executive-Strategy.md#mission) is the overarching stakeholder need. Assess each design decision against openness, vendor neutrality, determinism, security, observability, interoperability, evolvability, lifecycle economics, reliability, functional safety, cybersecurity and architectural independence. Economic benefit cannot offset unmet allocated assurance or reliability obligations.

Review the single 267-requirement Z12 against the 2030–2035 platform mission and today's distributed vehicle architectures. All implementation, integration and verification acceptance remain open. The review evaluates requirement necessity, atomicity, consistency, feasibility, applicability, measurement, evidence and ownership.

| Objective | Review focus |
|---|---|
| OBJ-SYS | Topology, component contracts, authority and system graph |
| OBJ-RT | Deterministic native execution |
| OBJ-PL | Hardware and deployment portability |
| OBJ-SVC | Lifecycle, services and observability |
| OBJ-CON | Semantic and standards interoperability |
| OBJ-HOST | Host and fleet boundaries |
| OBJ-NET | Network and IPC integration |
| OBJ-ASR | Safety, cybersecurity and lifecycle assurance |
| OBJ-VER | Verification and evidence |
| OBJ-SUP | Supplier adoption and economics |

## Admission criteria
The design review checks unique IDs and verification identities, populated normative requirements, acceptance criteria and exact applicability. Semantic overlap, licensed standards and target feasibility require accountable review. Verify design consistency across Z01–Z11 and the diagram atlas, preserve traceability, and record remaining issues in Z15. Do not approve implementation or production scope from a documentation review.

## Open external evidence
Physical target support, vendor dependencies, independent assessment, production quality processes, customer requirements and commercial acceptance require scope-specific evidence. No supplier endorsement or qualification is asserted.

## Documentation admission checks
- Cross-check every requirement's statement, acceptance, objective, applicability, gate, owner and design allocation. Derived records preserve exact canonical fields and stable IDs.
- Review design documents, diagrams and public-facing descriptions for consistent native execution, mandatory local observability, optional networked management and AI, deployment-unit policies and legacy/future interoperability. Check all relative and repository links and diagram source correspondence.
- Distinguish the three-controller initial bench from the four-controller physical portfolio acceptance. Check the target matrix, localization and templates against approved selection and evidence scope.
- Independent semantic and licensed-standards review remains required before external customer or product admission. The internally frozen baseline is authorized for development, not a substitute for independent agreement or qualification. See [baseline policy](BASELINE.md).
