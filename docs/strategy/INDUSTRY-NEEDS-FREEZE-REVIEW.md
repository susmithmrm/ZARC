# Industry needs and differentiation — requirements freeze review candidate

Date: 2026-12-02. Base: requirements-v1.1.0, c0bd2c392af986df052a8f0bfbf2a965702c7801. Status: strategic review and rationale for the proposed 1.2.0 successor; not a second normative register or independent stakeholder approval. Project-owner direction authorizes the review and requirements work. No implementation or production acceptance is authorized by this document.

## Purpose and boundaries

Make ZARC the preferred open, vendor-neutral engineering foundation for real-time automotive and intelligent embedded systems by removing repeated, non-differentiating engineering work across the product lifecycle. The target is earned adoption, not a claim of market leadership. Solve shared software engineering problems; allocate vehicle-specific control, safety goals, algorithms, manufacturing operations, cloud services, legal responsibility and commercial decisions to their owners. No new OS, parallel generic scheduler, duplicate standard, mandatory proprietary tools, or mandatory monolithic stack. Prefer native Zephyr, upstream contributions, maintained external providers, open contracts and lawful interoperability. A new component needs a demonstrated gap and an equivalent-scope comparative evaluation; existing standards and independent implementations are not intrinsically duplicates.

## Source and evidence register

Public evidence retrieved 2026-12-02. D = documented problem or survey result, B = publicly described benchmark capability (need inferred, not proof of company dissatisfaction), R = regulatory/standard context, H = hypothesis needing interviews or measurement. Sources are not endorsements. Survey respondents are not a census. Each URL identifies a public source, not a licensed normative specification.

| Source | Kind | Evidence / limitation |
|---|---|---|
| S01 [QNX developer survey, 2026-10-21](https://qnx.software/en/press-release/2026/qnx-research-finds-automotive-developers-spend-more-than-a-third-of-their-time-on-software-plumbing) | D | 1,100 developers; debugging/testing 44%, integration 39%, long cycles 37%; vendor-sponsored. |
| S02 [Eclipse/Perforce 2026 survey](https://www.perforce.com/resources/sca/2026-state-automotive-software-development-report/open-source-automotive) | D | Security 56% as OSS/proprietary integration challenge; survey, not universal. |
| S03 [European Commission Digital Vehicle Ecosystem](https://digital-strategy.ec.europa.eu/en/policies/digital-vehicle-ecosystem) | B | Shared open components, tooling, interfaces, portability; existing work including HAL4SDV is a reuse candidate. |
| S04 [McKinsey OEM software development, 2025-07-15](https://www.mckinsey.com/industries/automotive-and-assembly/our-insights/winning-the-automotive-software-development-race) | D | Parallel platform maintenance, supplier collaboration, scaled testing, requirements coordination; consulting analysis. |
| S05 [NXP CoreRide](https://www.nxp.com/applications/automotive/software-defined-vehicle%3ASOFTWARE-DEFINED-CARS) | D/B | Hardware/software integration, ECU consolidation, scalable architectures; vendor platform claims not independently tested. |
| S06 [Infineon SDV](https://www.infineon.com/industry-insights/software-defined-vehicles) | D/B | Integration, updates and validation complexity; automotive semiconductor and power/security context. |
| S07 [Woven Arene](https://woven.toyota/en/technology/arene/) and [systems engineering](https://woven.toyota/en/careers/people/systems-engineering-at-woven-by-toyota/) | D/B | Environment continuity, virtual validation and reuse; existing benchmark, not an unmet-market claim. |
| S08 [VW/Rivian winter testing, 2026-03-27](https://www.volkswagen-group.com/en/press-releases/software-defined-vehicles-joint-venture-rv-tech-successfully-completes-winter-testing-20235) | B | Production-intent zonal reference testing; private performance unavailable. |
| S09 [Hyundai Pleos, 2025-03-28](https://www.hyundai.com/worldwide/en/newsroom/detail/hyundai-motor-group-launches-%E2%80%98pleos%E2%80%99-software-brand%2C-unveiling-new-sdv-technologies-and-collaborations-0000000921) | B | Developer ecosystem and SDV; not proof of unmet need. |
| S10 [Geely Smart Geely 2025, 2021](https://www.geely.com/en/news/2021/geely-auto-smart-geely-strategy) | B | Historical integrated E/E and software ecosystem; not current product status. |
| S11 [Daimler Truck technology center](https://dtici.daimlertruck.com/vehicle-connectivity/) | B | Vehicle control, powertrain, diagnostics, functional safety and software validation scope. |
| S12 [AEF ISOBUS compatibility](https://www.aef-online.org/aef-tour/) | D/B | Common standard alone does not ensure cross-manufacturer compatibility. |
| S13 [European Commission vehicle data guidance](https://digital-strategy.ec.europa.eu/en/library/guidance-vehicle-data-accompanying-data-act) | R | Data-access obligations need product/market-specific allocation. |
| S14 [UNECE cybersecurity and updates](https://unece.org/transport/vehicle-regulations-wp29/standards/addenda-1958-agreement-regulations-141-160) | R | Vehicle approval and update compatibility responsibilities; no blanket compliance. |
| S15 [Eclipse S-CORE](https://eclipse.dev/score/) | B | Existing shared automotive runtime; complement, not reproduce. |
| S16 [ECS strategic research agenda mobility](https://ecssria.eu/2026_3.1) | D | Platform incompatibility, duplicated work, heterogeneous computing, productivity. |
| S17 [AlixPartners SDV survey, 2026-04-08](https://www.alixpartners.com/newsroom/sdv-survey-2026/) | D | Reuse, update efficiency, warranty and lifecycle economics; consulting survey. |
| S18 [2026 ECU parameterization survey](https://www.mdpi.com/2079-9292/15/12/2514) | D | Traceability, scale, toolchain continuity and legacy integration. |
| S19 [ASAM SOVD](https://www.asam.net/standards/detail/sovd/) and [FMI](https://fmi-standard.org/) | B | External interface candidates, versions and conformance pending. |
| S20 [European Commission repair information](https://single-market-economy.ec.europa.eu/sectors/automotive-industry/technical-harmonisation/access-vehicle-repair-and-maintenance-information_en) | R | Service access scope needs product-specific review. |
| S21 [McKinsey market through 2035, 2026-01-06](https://www.mckinsey.com/features/mckinsey-center-for-future-mobility/our-insights/mapping-the-automotive-software-and-electronics-landscape) | H/B | Future AI, compute, architecture trends; projections are uncertain. |

## Initial pain-point trace register

IDs here identify stakeholder needs, not additional normative requirements. References abbreviate ZARC- prefix. M = representative existing mapping, P = possible semantic gap to resolve, E = external responsibility. All are OPEN for evidence; mapping does not equal satisfaction. Acceptance below is a proposed portfolio-level evidence task or question, not a second requirement register.

| Need | Stakeholders | Evidence | Z12 mapping | Disposition and proposed outcome |
|---|---|---|---|---|
| N01 Duplicate low-level engineering | all engineering teams | S01,S03,S16 | RT-001,SUP-004,SUP-015 | P: extend necessity review beyond native execution; inventory reuse decisions and upstream paths. |
| N02 Hardware coupling | OEM, Tier 1/2, silicon | S05,S07 | PL-002/006/012,RT-001 | M: same benign application on two physical vendors, measured port hours. |
| N03 Platform/architecture fragmentation | OEM, suppliers | S04,S08,S10 | SYS-011/012,ADOPT-022/044 | M: same application in independent placements; allocated timing and behavior. |
| N04 Unbounded abstraction overhead | embedded, silicon | S01,S05 | SYS-010,RT-005,ADOPT-048/053 | M: native comparison for flash/RAM/CPU/latency/energy; document overhead and disabled features. |
| N05 Supplier/customer variants | OEM, tiers | S04,S18 | PL-005/009,SUP-011/017,ADOPT-036 | M: two controlled customer variants without core forks. |
| N06 Configuration errors and incompatibility | engineering, factory | S18 | PL-001/003/009/024,VER-023 | M: reject bad composition; reconcile build and deployment identities. |
| N07 Integration/debug effort | all engineering | S01,S04 | SYS-018,SVC-028/029,CON-032,VER-024 | P: compare defect isolation time and manual steps, not only build effort. |
| N08 Late hardware and integration testing | OEM, tiers, labs | S01,S07 | PL-023,VER-005/014,ADOPT-047/052 | M: same logical scenarios across virtual and physical fixtures, report correlation. |
| N09 Repeated validation and weak reuse | OEM, suppliers, assurance | S04,S16 | VER-001/007/017/021,ADOPT-042/052 | P: measure change-impact false exclusions and repeat-verification hours against baseline. |
| N10 Variant explosion in test matrix | OEM, test teams | S18 | VER-016/023,PL-003 | M: justify coverage set and feature interactions; do not imply exhaustive testing. |
| N11 Toolchain silos and trace loss | engineering, tool vendors | S18 | SUP-014,VER-001,CON-033 | M: independent exchange round trip with identifiers and trace links intact. |
| N12 Long onboarding and scarce engineering capacity | Tier 2/3, SMEs, OEM | S01,S04 | ADOPT-035/037/040/081 | M: independent novice build and port; report prerequisites, time and failure. |
| N13 Existing-system migration risk | OEM, commercial, aftermarket | S04,S18 | SUP-006,ADOPT-021/022/044 | M: staged coexistence with an existing-system peer and fallback; legal fixtures. |
| N14 Inconsistent signal semantics | OEM, tool vendors | S03,S19 | SYS-017,SVC-021,CON-001/022/031,ADOPT-019 | M: independent unit, validity, quality and version fixtures. |
| N15 Distributed fault containment | OEM, silicon | S05,S08 | SYS-001/015,NET-004,SVC-013 | M: allocated local behavior through host/link loss and recovery. |
| N16 Timing and resource interference | silicon, safety | S05,S16 | RT-002/009/022/026,ASR-002 | M: measured exact configuration and independence under approved workload. |
| N17 Network bandwidth, timing, power | OEM, silicon | S05,S06 | NET-007,ADOPT-014/015,RT-021 | M: allocated QoS, clock uncertainty, wake and resource behavior. |
| N18 Host/accelerator coupling | HPC, silicon | S05,S15,S16 | SYS-009,HOST-012,RT-029,PL-018 | M: replace selected host/provider and maintain controller authority. |
| N19 Open/proprietary security integration | suppliers, assurance | S02,S06 | ASR-003/004/005/011,VER-003,SUP-011 | M: documented risk allocation and independent authorization/conformance evidence. |
| N20 Safety evidence cost and change impact | OEM, safety assessors | S04,S06 | ASR-001/002/028,ADOPT-024/025,VER-021/022 | M: scoped assurance and impact review; no inherited certification. |
| N21 Update compatibility and recovery | OEM, fleet, service | S06,S14,S17 | ASR-006/007/017/019/030,ADOPT-028 | M: exact installed identity, approved recovery and multi-unit compatibility. |
| N22 Long-tail maintenance and supplier EOL | OEM, silicon, service | S04,S17 | SUP-003,ADOPT-010/034/038 | M: dependency EOL and migration route; support scope and costs explicit. |
| N23 Fleet rollout variability and offline nodes | fleet, OEM | S14,S17 | HOST-014/015,ADOPT-028 | M/E: controller boundary evidence; external fleet coordination remains external. |
| N24 Diagnostic interoperability and repair access | service, aftermarket, OEM | S13,S19,S20 | SVC-015/016,ADOPT-017/018/030/077,ASR-029 | P/E: authorized data access contract and independent repair fixture; legal owner decides scope. |
| N25 Customer data privacy and provenance | OEM, fleet, service | S13 | ADOPT-029,HOST-014,ASR-027/029 | M: allocated purpose, retention, access and disposition. |
| N26 Manufacturing provisioning and trace | OEM, Tier 1/3, factory | H | ADOPT-009,PL-024,ASR-019 | M: unit record and exact configuration; interview factory teams before broader claims. |
| N27 Hardware errata/substitutions | silicon, suppliers | S05,S06,H | ADOPT-010,PL-010/012,SUP-003 | M: trace stepping, substitution and affected verification. |
| N28 Electrification, power and thermal constraints | EV, commercial, silicon | S06,S21 | ADOPT-004/007/008/048,ASR-013,SVC-023 | M/E: bounded integration, not battery or motor algorithm ownership. |
| N29 Cross-manufacturer agricultural compatibility | off-highway OEM, implement suppliers | S12 | ADOPT-021,SYS-002/003,PL-010 | M: independent selected ISOBUS peer; AEF certification external. |
| N30 Heavy-duty/multistage variants | trucks, buses, bodybuilders | S11,H | ADOPT-021/030,SUP-017 | P: bodybuilder/retrofit acceptance and update responsibility review, independent pilot needed. |
| N31 AI lifecycle, uncertainty and resource budgets | OEM, silicon, AI teams | S21,H | ADOPT-054/056/057/058/059/061/062/063/064/065/067/068/069/070,VER-019 | M: bounded advisory operation, identity, evaluation and unavailable behavior. |
| N32 Supply-chain economics and license dependence | procurement, supplier, OEM | S03,S17 | SUP-016,VER-003/017,ADOPT-042 | M: equivalent scope total cost and license constraints; negative outcomes published. |
| N33 Open ecosystem trust and succession | SMEs, OEM, OSS | S02,S03,S15 | ADOPT-039,SUP-001/004/018 | M: independently exercised contribution and replacement, governance and maintenance ownership. |
| N34 Market-specific compliance | OEM, assurance | S13,S14,S20 | ADOPT-025/026/027/030/032/033,SUP-017 | M/E: market applicability matrix; approval holder responsible. |
| N35 Future compute and technology evolution | OEM, silicon, ecosystem | S16,S21 | SUP-015,SYS-009,PL-011/018,ASR-014 | P: horizon review for new ISA/compute, connectivity, energy and crypto migration; no speculative mandatory stack. |
| N36 Access to independent evidence and partner evaluations | all | S03,S17,H | ADOPT-051/080/082,VER-017 | P: include explicit sector and regional coverage gaps, partner consent and evidence status. |
| N37 Contract/IP separation and supplier substitution | OEM, suppliers | S04,S17 | SUP-011/017/018,PL-011 | M: independent exchange with no prohibited source disclosure, replacement conformance. |
| N38 Distributed release/observability identity | OEM, service, test labs | S07,S18 | SYS-018,PL-024/025,SVC-008,CON-032,VER-024 | M: detect intent/config/build/deployment/observation mismatch; no second configuration authority. |

## Stakeholder and region coverage plan

Representative evidence is not every company. Expand a registry per organization, region, sector, role, source, public vs interview status, existing solution, pain, severity/impact measure, affected workflows, normative allocation, acceptance and open uncertainties. Include Europe (VW, BMW, Mercedes-Benz, Stellantis, Renault, Volvo, Daimler Truck, Bosch, Continental/Aumovio, ZF, Forvia, Valeo); North America (GM, Ford, Tesla, Rivian, PACCAR, Aptiv, QNX); Japan (Toyota/Woven, Honda, Nissan, Denso, Aisin, Renesas); Korea (Hyundai/Kia/Pleos, Hyundai Mobis, LG); China (BYD, Geely, SAIC, Chery, NIO, XPeng, Huawei); India and other markets (Tata Motors, Mahindra, Ashok Leyland, regional suppliers); off-highway (John Deere, CNH, AGCO, Caterpillar, Komatsu); semiconductor (NXP, Infineon, Renesas, ST, TI, Qualcomm, NVIDIA, AMD, Arm, Microchip); tools/standards (Vector, ETAS, Elektrobit, dSPACE, MathWorks, Synopsys, Cadence, Eclipse, AUTOSAR, COVESA, ASAM, FMI, SOAFEE, Zephyr). Also Tier 2/3 SMEs, independent repairers, fleet operators, bodybuilders, factory/EOL teams, labs, assessors, research and public authorities. These are outreach/benchmark candidates, not company-specific findings. No inferred private roadmap or endorsement.

## Proposed normative change requests (not approved Z12 wording)

C01 / RT-001, SUP-015: For every proposed ZARC-owned capability, require problem and stakeholder trace, assessment of existing maintained native/upstream/standard alternatives (scope, license, maturity, constraints), decision and lifecycle owner. Evidence: review representative core, host, tool and integration changes; reject unnecessary parallel implementation where an admitted alternative meets the allocation. Reuse-first, but allow justified independent implementations where portability, safety, maintenance or measurable engineering outcome requires them. Existing RT-001 applies to embedded execution; avoid duplicating it.

C02 / VER-017, ADOPT-042, ADOPT-081: Extend predefined comparative protocol to include defect isolation and repeat-verification work, human/manual actions and change-impact correctness for selected cross-supplier scenario. Evidence: matched workload and participant roles, known seeded benign configuration defects, recorded diagnosis and regression selection, effort and missed defects, negative results and uncertainty. Existing 30% effort, 25% lifecycle cost and 30-minute build remain hypotheses until equivalent-scope evidence.

C03 / ADOPT-082, SUP-015: Maintain a stakeholder/sector/region needs coverage register for each portfolio review, distinguish public evidence, inferred needs, partner-confirmed needs and missing information, record external responsibilities and justified exclusions. Evidence: trace each admitted need to Z12 or external owner and each Z12 requirement to objective/need, with explicit open gaps. Expand representative evaluations to commercial/off-highway, maintenance, manufacturing and tool/assurance roles; do not claim every organization evaluated.

C04 / ADOPT-030, ADOPT-077, HOST-014: Assess whether existing authorized service and data access contracts sufficiently allocate third-party repair, bodybuilder and multistage vehicle use cases. If not, add narrowly scoped product-selected read-only access and maintenance conformance criteria; authorization, privacy, safety and legal obligations are product-specific. Do not prescribe unrestricted remote physical control or duplicate SOVD.

C05 / SUP-015: Include horizon-scanning and trigger-based assessment of future architecture, safety/security, energy and engineering changes, with versioned supported and deferred disposition. Evidence: quarterly public review, annual portfolio review and significant standards/technology trigger; no automatic expansion of mandatory core. Existing cadence already addresses much of this; review as acceptance clarification, not a duplicate.

## Review and freeze gates

1. Preserve published requirements-v1.1.0 and immutable tag; Z12 is sole normative register.
2. Expand source register and independent stakeholder consultations; resolve or explicitly allocate all relevant gaps and exclusions. No universal company-coverage claim.
3. Review each of 267 rows for necessity, semantic duplication, atomicity, consistency, testability, feasible allocations and source/need trace. Record retain/revise/retire with rationale. Existing exact uniqueness is not semantic uniqueness.
4. Review C01–C05 with maintainers and appropriate independent stakeholders. Consolidate overlapping wording into existing IDs where appropriate; new IDs only for genuine unallocated needs. Preserve retired IDs and version history.
5. Update canonical Z12, derived trace, architecture allocations, applicability, manifest and release notes together under BASELINE.md; run exact-commit requirements checks. Record any unmet independent review or licensed evidence explicitly.
6. Approve a successor internal baseline only after required gates; no implementation or market acceptance implied. Do not move published tag. Production acceptance and adoption proof remain separate.
7. For evolving needs, record change requests and impact on previously accepted evidence; use release-specific version and change control rather than an unchangeable permanent requirement set.

Initial limitation: primary and secondary public sources and representative mapping only; no external interviews, full line-by-line semantic verdicts, independent standards/licensing review, or actual benchmarks. No company-specific pain is assumed from product announcements. This document proposes a structured route to freeze, not a completed final freeze.
