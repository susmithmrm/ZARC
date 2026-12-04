# ZARC — Zephyr Automotive Real-Time Control

**An open engineering foundation for automotive and off-highway software.**

Engineering vehicle software should not require rebuilding the same integration and verification process for every processor, supplier or vehicle generation. ZARC connects portable function logic, explicit composition contracts, native execution, virtual experiments and traceable evidence.

ZARC uses existing operating systems and selected upstream technologies. It is not a new operating system, a general-purpose simulator or a qualified production vehicle controller.

## Start with the problem you want to solve

| I want to… | Read or run |
|---|---|
| Understand the system | [Architecture](docs/architecture.md) · [Interface contracts](docs/contracts.md) |
| Run a local demonstration | [Demonstration guide](docs/demo.md) · [Reference laboratory](docs/reference-lab.md) |
| Compare execution environments | [Combined provider workflow](docs/combined-provider.md) · [Provider inventory](docs/provider-inventory.md) |
| Observe reference behavior | [3D observation](docs/twin-reference.md) · [Running reference](docs/live-reference.md) |
| Understand the development status | [Requirements and evidence](requirements/README.md) · [Requirements 5.0.0](docs/requirements/5.0.0/README.md) · [Open work](docs/remaining-work.md) |
| Contribute engineering evidence | [Quality and verification](docs/quality.md) · [Assurance](docs/assurance.md) · [Contributing](CONTRIBUTING.md) |

[**Browse the complete documentation**](docs/index.md) · [GitHub Actions](https://github.com/zarc-labs/ZARC/actions)

## Quick start

Requirements: CMake 3.20+, a C17 compiler, Python 3.10+ and Git. Use a full, clean checkout.

```sh
git clone https://github.com/zarc-labs/ZARC.git
cd ZARC
cmake -S . -B build
cmake --build build --config Debug
ctest --test-dir build -C Debug --output-on-failure
python tools/check_requirements.py
python tools/compose.py examples/thermal/composition.json
```

The dependency-free host suite covers thermal behavior, typed composition, recorded scenarios, provider report ingestion, seeded input variation, observation epochs, incident and coordination contracts, scoped evidence, observation links, component exchange, release-review inputs, synthetic plant and signal mapping, and requirements consistency. Optional external provider execution and browser validation use separate workflows.

The controller validates temperature, time, sequence and quality and emits a simulated demand. Four logical scenarios exercise nominal behavior and invalid observations. No physical actuator is connected. The [Zephyr port](ports/zephyr/README.md) runs the portable logic using native execution facilities.

## Engineering capabilities

| Area | Current scope |
|---|---|
| Composition | Single-node typed contracts and deterministic exact-version plans |
| Execution | Host C, Zephyr native_sim, QEMU, Renode, coordinated SIL Kit |
| Observation | Local recorded/actual running C reference, 3D view, finite SSE, MDF and [coherent observation groups](docs/observation-link.md) |
| Models and semantics | Synthetic plant, bounded FMI and Chrono experiments, VSS mapping |
| Engineering lifecycle | Facts, change impact, offline topology, incident reproduction, logical coordination, scoped evidence, [component exchange](docs/component-exchange.md) and [release review inputs](docs/release-review-inputs.md) |
| Verification | Fixed and seeded fixtures, same-revision comparisons, host timing samples and structural coverage candidates |

These are scoped development and verification candidates, not production admission. See the [published requirements releases](https://github.com/zarc-labs/ZARC/releases) and the [5.0.0 approval record](docs/requirements/5.0.0/approval.json) for baseline authority. The [2.0.0 candidate](docs/requirements-v2/Z12.csv) describes the scope of the existing implementation mappings. The [current mapping](requirements/CURRENT-IMPLEMENTATION.csv) identifies partial implementation paths and unmapped obligations. Passing CI does not close independent acceptance.

ZARC is distributed under the [MIT license](LICENSE); see [third-party notices](THIRD_PARTY_NOTICES.md) for external components.
