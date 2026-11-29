# ZARC — Zephyr Automotive Real-Time Control

**Open, modular, observable and continuously evolvable real-time software for intelligent vehicles and embedded systems.**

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

**Requirements baseline: ZARC Requirements 1.0.0** — [frozen and released for internal development](https://github.com/susmithmrm/ZARC/releases/tag/requirements-v1.0.0). See [baseline and change control](docs/architecture/BASELINE.md). Implementation and product verification are not accepted. The single 267-entry [Z12](docs/architecture/12-Requirements-Verification.csv) defines required outcomes. See [implementation plan](docs/IMPLEMENTATION-STATUS.md) and [derived trace](docs/REQUIREMENT-TRACE.csv). See the [logical software architecture baseline decision](docs/realization/LOGICAL-BASELINE.md), [software architecture](docs/realization/SOFTWARE-ARCHITECTURE.md), and [review-ready detailed architecture](docs/detailed-design/ARCHITECTURE-COMPLETION.md). Internal logical design freeze is separate from SWE.2 configuration admission and independent agreement. No product qualification or partner endorsement is claimed.

## Design commitments

The minimum platform includes a resolved native composition, versioned contracts, deployment-unit policy and authorized visibility. A standalone controller may use local engineering extraction; it need not run a host, cloud, networked management or AI service. Portfolio-level acceptance covers both distributed legacy networks and future multi-controller zonal/centralized architectures, independent silicon vendors, supplier component exchange and measurable lifecycle economics. No claim of support or market leadership follows from specification alone.

## Explore and integrate

[Project site](https://susmithmrm.github.io/ZARC/) · [Vehicle architecture](https://susmithmrm.github.io/ZARC/modern-architecture.html) · [Partner guide](https://susmithmrm.github.io/ZARC/platform-adoption.html) · [Architecture index](docs/architecture/00-README.md) · [Diagrams](docs/architecture/diagrams/README.md)

## Repository layout

- [Documentation](docs/) contains the requirements and architecture baselines, detailed design, and [operational guides](docs/guides/).
- [Site](site/) contains the public pages, [presentation assets](site/assets/), and vendored browser dependencies. See the [publication guide](docs/guides/PAGES.md) for local preview.
- [Tools](tools/) contains engineering and evidence commands, including the [local telemetry bridge](tools/lab/telemetry_bridge.py).
- [Tests](tests/) contains runtime and engineering checks, [renderer tests](tests/renderers/), and [fixtures](tests/fixtures/).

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

These commands are development-environment entry points, not acceptance evidence. The implementation phase will assess the retained source against Z12. No physical vehicle hardware is authorized by this quick start. See the [implementation plan](docs/IMPLEMENTATION-STATUS.md).


## License

[MIT](LICENSE). Third-party dependencies retain their respective licenses. No compulsory ZARC-specific runtime royalties; selected vendor dependencies may have separate terms.
