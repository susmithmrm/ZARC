# ZARC — Zephyr Automotive Real-Time Control

**Open, modular, observable and continuously evolvable real-time software for intelligent vehicles and embedded systems.**

**Founder:** Drisya Chandrika Surendran · **Co-founder:** Susmith Manalil Radhakrishnan

**Project author and maintainer:** Susmith Manalil Radhakrishnan · [MIT License](LICENSE) · [Third-party notices](THIRD_PARTY_NOTICES.md)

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

**Requirements baseline:** [ZARC Requirements 1.0.0](https://github.com/susmithmrm/ZARC/releases/tag/requirements-v1.0.0), frozen for internal development. [Z12](docs/architecture/12-Requirements-Verification.csv) defines the required outcomes. See [baseline and change control](docs/architecture/BASELINE.md) and the [implementation and evidence guide](docs/IMPLEMENTATION-STATUS.md) for design status, configuration admission, and open verification work. No product qualification or partner endorsement is claimed.

## Design commitments

The minimum platform includes a resolved native composition, versioned contracts, deployment-unit policy and authorized visibility. A standalone controller may use local engineering extraction; it need not run a host, cloud, networked management or AI service. Portfolio-level acceptance covers both distributed legacy networks and future multi-controller zonal/centralized architectures, independent silicon vendors, supplier component exchange and measurable lifecycle economics. No claim of support or market leadership follows from specification alone.

## Explore and integrate

[Project site](https://susmithmrm.github.io/ZARC/) · [Vehicle architecture](https://susmithmrm.github.io/ZARC/modern-architecture.html) · [Partner guide](https://susmithmrm.github.io/ZARC/platform-adoption.html) · [Architecture index](docs/architecture/00-README.md) · [Diagrams](docs/architecture/diagrams/README.md)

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
