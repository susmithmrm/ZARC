# ZARC — Zephyr Automotive Real-Time Control

**One open software foundation for embedded real-time control, from today's vehicle controllers to tomorrow's software-defined vehicles.**

ZARC is an open engineering project built around the Zephyr real-time operating system (RTOS). Its goal is to make control software easier to integrate, inspect, maintain and reuse across hardware vendors and vehicle architectures.

**Current project status:** Candidate software and simulator fixtures exist. Requirements and logical architecture are available for internal development. Physical validation, independent assurance and production qualification remain open.

[Explore the website](https://zarc-labs.github.io/ZARC/) · [Engineering status](docs/IMPLEMENTATION-STATUS.md) · [Contribute](CONTRIBUTING.md)

<a id="start-here"></a>

## Choose your starting point

| Your interest | Start here |
|---|---|
| Sponsors and partners | [Partnerships and sponsorships](https://zarc-labs.github.io/ZARC/partnerships.html) · [Proposed prototype](https://zarc-labs.github.io/ZARC/prototype.html) |
| Vehicle manufacturers and system architects | [Interactive vehicle architecture](https://zarc-labs.github.io/ZARC/modern-architecture.html) |
| Tier 1/2 suppliers and semiconductor vendors | [Partner adoption and candidate configurations](https://zarc-labs.github.io/ZARC/platform-adoption.html) |
| Embedded software developers | [Quick start](#quick-start) · [Native Zephyr setup](platform/zephyr/README.md) |
| Quality, safety and verification teams | [Evidence and verification](docs/HIL-AND-EVIDENCE.md) · [Process preparation](docs/process/README.md) |
| Researchers, students and first-time readers | [Architecture index](docs/architecture/00-README.md) · [Diagram atlas](docs/architecture/diagrams/README.md) |
| Zero-cost local virtual lab | [One-command desktop simulation and interactive view](docs/guides/ZERO-BUDGET-STACK.md) |

## Support independent open-source engineering

Voluntary sponsorship helps sustain ZARC's founder and maintainers, research, implementation, documentation, testing and laboratory infrastructure. The aspirational annual funding objective is **€120,000**, including **€84,000 gross maintainer compensation**; no funding or income is guaranteed. ZARC is an independent MIT-licensed project, not a company or commercial services offering. Sponsors do not purchase exclusive access, feature commitments, paid influence or technical acceptance.

[Funding goals, voluntary tiers and transparency policy](https://zarc-labs.github.io/ZARC/partnerships.html#sustainability) · [Hardware and prototype plan](https://zarc-labs.github.io/ZARC/prototype.html#hardware)

## Support independent open-source engineering

Voluntary sponsorship helps sustain ZARC's founder and maintainers, research, implementation, documentation, testing and laboratory infrastructure. The aspirational annual funding objective is **€120,000**, including **€84,000 gross maintainer compensation**; no funding or income is guaranteed. ZARC is an independent MIT-licensed project, not a company or commercial services offering. Sponsors do not purchase exclusive access, feature commitments, paid influence or technical acceptance.

[Funding goals, voluntary tiers and transparency policy](https://zarc-labs.github.io/ZARC/partnerships.html#sustainability) · [Hardware and prototype plan](https://zarc-labs.github.io/ZARC/prototype.html#hardware)

<a id="architecture-principles"></a>

## What ZARC proposes

ZARC uses reusable software components and explicit interfaces while preserving independent local authority for physical control. The same foundation targets four intended deployment profiles:

| Profile | Example placement |
|---|---|
| Edge (E) | Distributed electronic control unit (ECU) |
| Companion (C) | Controller alongside central or domain compute |
| Zone (Z) | Zonal I/O and power supervision |
| Island (I) | Real-time domain inside a heterogeneous system-on-chip |

These are design profiles, not a list of supported production targets.

- **Native Zephyr first:** use native platform facilities and a portable C17 domain core.
- **Open contracts:** reusable components, explicit interfaces and versioned deployment units.
- **Local control:** deterministic authority independent of a host, cloud or optional advisory AI service.
- **Authorized visibility:** topology, health, diagnostics, timing, resources, versions and provenance.
- **Lifecycle management:** defined update, compatibility, migration and recovery policies.

## Mission

ZARC shall provide an open, vendor-neutral, deterministic, secure, observable, interoperable and continuously evolvable real-time software foundation for automotive and intelligent embedded systems, enabling manufacturers and suppliers to reduce total lifecycle costs while maintaining functional safety, cybersecurity, reliability and architectural independence throughout the product lifetime.

The strategic ambition is to become the preferred open-source real-time platform for automotive OEMs, Tier 1 and Tier 2 suppliers, semiconductor manufacturers and embedded developers by 2030–2035. This is a goal, not a claim of market leadership.

<a id="project-maturity"></a>

## Engineering authority and maturity

The [requirements baseline 1.0.0](https://github.com/zarc-labs/ZARC/releases/tag/requirements-v1.0.0) is the original internal-development freeze. The [Z12 requirements 1.1.0 register](docs/architecture/12-Requirements-Verification.csv) carries the approved VER-017 change. The release tag identifies the published snapshot. The [baseline policy](docs/architecture/BASELINE.md) governs changes.

| Stage | Status |
|---|---|
| Requirements | Frozen for internal development |
| Logical architecture | Published internal design snapshot |
| Software engineering | Candidate implementations and simulator fixtures exist |
| Physical validation | Open |
| Independent assurance and production release | Open |

Portfolio-level acceptance covers distributed legacy networks, future multi-controller zonal and centralized architectures, supplier component exchange, multiple silicon vendors and measurable lifecycle economics. A standalone reference need not depend on networked management or AI.

Coverage and evidence are configuration-specific. No partner endorsement, production qualification or physical hardware support is implied. See [implementation status](docs/IMPLEMENTATION-STATUS.md) for the authoritative paths to current evidence and open work.

## Quick start

### Windows

```powershell
cmake --preset desktop-windows
cmake --build --preset desktop-windows
ctest --preset desktop-windows
```

### Linux

```bash
cmake --preset desktop-linux
cmake --build --preset desktop-linux
ctest --preset desktop-linux
```
Use the preset matching your host. Windows requires MSVC and CMake available in the shell; Linux requires Ninja and GCC or Clang. Keep separate build directories for each operating system.

These presets run the desktop development checks. For native simulator verification, see the [Zephyr Twister setup](platform/zephyr/README.md). For public assets and renderer checks, use the [Pages verification command](docs/guides/GITHUB-PAGES.md). The [implementation and evidence guide](docs/IMPLEMENTATION-STATUS.md) explains where acceptance decisions and open evidence are recorded.

Quick-start translations: [简体中文](docs/localization/quickstart.zh-CN.md) · [한국어](docs/localization/quickstart.ko.md). Both are drafts pending technical language review.

<a id="repository-layout"></a>

<details>
<summary>Repository layout</summary>

| Location | Contents |
|---|---|
| [include/zarc](include/zarc/) and [src](src/) | Public portable C APIs and their implementations |
| [interfaces](interfaces/) | Cross-process and wire contracts |
| [platform/zephyr](platform/zephyr/) and [platform/desktop](platform/desktop/) | Native Zephyr applications, adapters, and tests, plus desktop transport adapters |
| [apps](apps/) and [host](host/) | Desktop reference applications and optional host integrations |
| [config/targets](config/targets/) | Candidate target manifests |
| [docs/architecture](docs/architecture/), [docs/realization](docs/realization/), and [docs/detailed-design](docs/detailed-design/) | Requirements and system design, logical architecture and admission records, and work-package design and findings |
| [docs/guides](docs/guides/) and [docs/localization](docs/localization/) | Operational guidance and translated quick starts |
| [tools](tools/) | Engineering and evidence commands, including the local telemetry bridge |
| [tests](tests/) | Portable checks, [host and protocol tests](tests/host/), [renderer tests](tests/renderers/), and [fixtures](tests/fixtures/) |
| [site](site/) and [.github/workflows](.github/workflows/) | Public pages and the workflows that check, package, and publish repository artifacts |

</details>

<a id="license"></a>

## Governance and license

**Founder, project owner and maintainer:** Drisya Chandrika Surendran.

[Engineering policy](AGENTS.md) · [Contribution guide](CONTRIBUTING.md) · [MIT License](LICENSE) · [Third-party notices](THIRD_PARTY_NOTICES.md) · [Terminology glossary](docs/localization/GLOSSARY.md)

Third-party dependencies retain their respective licenses. No compulsory ZARC-specific runtime royalties; selected vendor dependencies may have separate terms.

