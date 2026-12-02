# ZARC requirements 2.0.0 — candidate requirements model

Status: PREPARATION / NOT FROZEN. The published 1.1.0 baseline remains authoritative on main. This directory is the proposed replacement model, not an additional active normative baseline. The unmerged 1.2.0 proposal is preserved as reconciliation input. No implementation or production acceptance is established by this candidate.

## L0 mission and boundaries

Enable independent organizations to engineer, integrate, verify, operate and evolve automotive and off-highway software across admitted targets and suppliers, with demonstrably less non-differentiating work and no weakening of allocated safety, security, timing or product obligations. Leadership is a goal, not an established fact.

ZARC owns only justified gaps. Prefer existing upstream/native implementations, applicable standards, interoperability and lawful provider reuse. No new operating system, competing generic simulator, duplicate standard, mandatory proprietary platform, universal abstraction or blanket compliance claim. Zephyr remains the native embedded reference; any other runtime requires independent admission. Conventional vehicle support remains necessary. Vehicle-specific control algorithms, product safety decisions, homologation, cloud service operation, tool licensing and supplier IP remain with their allocated owners. AI is optional and cannot acquire direct resource authority or replace independent acceptance.

## Hierarchy and authority

- L0: mission and scope in this document, not a counted requirement.
- L1: NEEDS.csv contains identified stakeholder needs, with SOURCES.csv evidence and limitations.
- L2: Z12.csv outcome rows describe measurable system/portfolio outcomes.
- L3: Z12.csv allocated requirement rows define necessary technical, organizational or integration obligations. Each has a parent L2 and source need(s).
- L4: Verification_ID, Verification_method, Acceptance and planned gate fields are verification obligations, not separate requirement counts. Implementation evidence is NOT RUN throughout.

One candidate register; no count target. Counts are derived, not approval conditions. Each row shall have a distinct obligation, an owner, scope, verification method and objective acceptance or a specifically recorded open dependency. L2 outcomes are not to be implemented twice as L3 capabilities. Requirements are not design decisions: any predecessor design references and gates in the reconciliation ledger are historical planning input, not a frozen 2.0 architecture. A selected feature is not universally mandatory; ALL applies at its declared allocation scope, not necessarily every image. Unknown applicability is OPEN, never an automatic exclusion. SCOPE-DICTIONARY.csv records predicates for review; a new selector is not implied by renaming it.

## Evidence and differentiation

STAKEHOLDER-COVERAGE.csv distinguishes public evidence from unassessed organizations and groups. Public vendor capabilities are benchmarks, not private problem statements or confirmed demand. Sources were researched during preparation on 2026-12-02; publication dates, applicable versions, license terms and confidential requirements must be independently checked before use as normative evidence. ALTERNATIVES.csv records initial dispositions; retain, reuse, interoperate, complement, defer or develop only after explicit need and comparison. A provider with an equivalent capability is a reuse candidate, not an invitation to duplicate it.

Compare against a pinned native reference and selected lawful automotive workflow with equivalent functionality, resources, assurance, lifecycle scope and task definitions. Report porting and onboarding effort separately; also integration, debugging, test reuse/reverification, defects, engineering cost, runtime resources, timing and energy where allocated. Use repeatable scenarios, independent engineers and disclosed uncertainty. No predetermined improvement percentage or claim of industry superiority. Missing comparable evidence is OPEN. Security and safety evidence cannot be waived to improve metrics.

## Preservation and change decisions

RECONCILIATION.csv maps every published predecessor ID, exact applicability, method, owner, gate and prior candidate to a primary and all successors. Exact published and prior-candidate acceptance text is retained in the primary successor. This proves structural conservation only, not semantic equivalence or feasibility. Proposed retirement of SUP-002 into ASR-008 and VER-007 into VER-021 preserves the acceptance obligations in the successors. New proposals ENG-003, ENG-026 and ENG-031 were consolidated into existing requirements rather than counted twice; see PROPOSAL-DISPOSITIONS.csv. The new proposal IDs were normalized to ZARC branding before any freeze. Reallocation and split clauses must be independently reviewed, including native-reference scope changes and renamed conventional interoperability/import scopes. Do not silently remove obligations; record explicit retirement rationale and all successors.

The internal overlap screen compared normalized L3 statements with content-token similarity: ADOPT-081/TEC-009 (onboarding versus porting) and PL-005/ADOPT-036 (independent policy versus deterministic composition) were reviewed as distinct; this is a heuristic, not exhaustive semantic proof. The broader internal reconciliation preserved necessary obligations conservatively and still needs independent clause-level review. REVIEW-PLAN.csv is a per-row open review plan; it is not review completion. NEED-TRACE.csv is a derived reverse index. No implementation or acceptance evidence has been promoted.

## Admission

See FREEZE-GATES.md. A requirement count may rise or fall until independent necessity, overlap, scope, feasibility and evidence review is satisfied. Do not merge this directory into main as a competing baseline. Promotion must be a reviewed atomic replacement of the current canonical register, its traceability, architecture and tooling, with immutable historical tags and an approved release workflow.

## Rewrite branch reconciliation

The integrated rewrite's 64 local proposals were reconciled against this candidate. Five existing requirements were strengthened (ADOPT-022, PL-003, SYS-017, RT-034, RT-006) and two distinct sample admission and ordered-stream obligations added (TEC-012, TEC-013). All prior acceptance text remains intact. These allocations are candidate-only; independent semantic review, physical proof and product admission remain OPEN. See ../../requirements/proposal-reconciliation.json and ../../requirements/IMPLEMENTATION-ALLOCATION.csv. No fixed requirement count.
