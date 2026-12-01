# ZARC — Zephyr Automotive Real-Time Control

**Open, modular, observable and continuously evolvable real-time software for intelligent vehicles and embedded systems.**

**Founder:** Drisya Chandrika Surendran

**Project owner and maintainer:** Drisya Chandrika Surendran · [MIT License](LICENSE) · [Third-party notices](THIRD_PARTY_NOTICES.md)

## Start here

ZARC is an open engineering project for embedded real-time software. It proposes a common foundation that can be configured for different vehicle and edge-controller architectures rather than requiring a separate software stack for each deployment.

| If you want to… | Start with |
|---|---|
| Understand the project visually | [Public project site](https://zarc-labs.github.io/ZARC/) |
| Evaluate the architecture | [Architecture index](docs/architecture/00-README.md) |
| Build and test a candidate | [Quick start](#quick-start) and [Zephyr setup](platform/zephyr/README.md) |
| Check progress and outstanding work | [Implementation status](docs/IMPLEMENTATION-STATUS.md) |
| Contribute | [Contribution guide](CONTRIBUTING.md) |

## Project maturity

| Area | Current position |
|---|---|
| Requirements | Version 1.0.0 frozen for internal development |
| Logical architecture | Published internal design snapshot |
| Software engineering | Candidate implementations and simulator fixtures exist; coverage and evidence are configuration-specific |
| Physical validation | Open; candidate targets do not establish hardware support |
| Independent assurance and production release | Open; no automotive qualification claimed |

## Mission

ZARC shall provide an open, vendor-neutral, deterministic, secure, observable, interoperable and continuously evolvable real-time software foundation for automotive and intelligent embedded systems, enabling manufacturers and suppliers to reduce total lifecycle costs while maintaining functional safety, cybersecurity, reliability and architectural independence throughout the product lifetime.

ZARC aims to become the preferred open-source real-time platform for automotive OEMs, Tier 1 and Tier 2 suppliers, semiconductor manufacturers and embedded developers by 2030–2035, while remaining compatible with today's distributed electronic architectures.

| Deployment | Intended profile |
|---|---|
| Distributed CAN/CAN FD/LIN ECU | Edge (E) |
| Hybrid/domain and central compute companion | Companion (C) |
| Zonal I/O and power supervision | Zone (Z) |
| Heterogeneous SoC real-time domain | Island (I) |

## Architecture principles

- Native Zephyr first, portable C17 domain logic, independently versioned components and static composition by default.
- Deployment-unit replacement and update policy; compatible state migration and approved recovery.
- Authorized system visibility: topology, health, diagnostics, timing, resources, versions and provenance.
- Local deterministic authority independent of host, cloud and advisory AI; management is bounded.
- Open interfaces, multi-vendor portability, measurable lifecycle economics, one requirements baseline.

**Requirements baseline:** [ZARC Requirements 1.0.0](https://github.com/zarc-labs/ZARC/releases/tag/requirements-v1.0.0), frozen for internal development. [Z12](docs/architecture/12-Requirements-Verification.csv) defines the required outcomes. See [baseline and change control](docs/architecture/BASELINE.md) and the [implementation and evidence guide](docs/IMPLEMENTATION-STATUS.md) for design status, configuration admission, and open verification work. No product qualification or partner endorsement is claimed.

## Design commitments

The minimum platform includes a resolved native composition, versioned contracts, deployment-unit policy and authorized visibility. A standalone controller may use local engineering extraction; it need not run a host, cloud, networked management or AI service. Portfolio-level acceptance covers both distributed legacy networks and future multi-controller zonal/centralized architectures, independent silicon vendors, supplier component exchange and measurable lifecycle economics. No claim of support or market leadership follows from specification alone.

## Explore the architecture and partner resources

[Project site](https://zarc-labs.github.io/ZARC/) · [Vehicle architecture](https://zarc-labs.github.io/ZARC/modern-architecture.html) · [Partner guide](https://zarc-labs.github.io/ZARC/platform-adoption.html) · [Architecture index](docs/architecture/00-README.md) · [Diagrams](docs/architecture/diagrams/README.md)

## Repository layout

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


## License

[MIT](LICENSE). Third-party dependencies retain their respective licenses. No compulsory ZARC-specific runtime royalties; selected vendor dependencies may have separate terms.
