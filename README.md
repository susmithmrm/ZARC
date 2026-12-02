# ZARC — Zephyr Automotive Real-Time Control

**An open engineering foundation for automotive and off-highway software.**

ZARC connects portable vehicle-function logic, explicit composition contracts, native execution, virtual experiments and traceable verification. The objective is to reduce integration and lifecycle engineering effort without weakening allocated timing, safety, security or recovery obligations. ZARC uses existing operating systems and qualified upstream technologies where appropriate; it is not an operating system, a general-purpose simulator or a production vehicle controller.

## Explore ZARC

| Start here | What you will find |
|---|---|
| [Documentation](docs/index.md) | Architecture, contracts, implementation, demonstrations and development |
| [System architecture](docs/architecture.md) | Responsibilities and deployment boundaries |
| [Reference laboratory](docs/reference-lab.md) | Host and native ECU execution, replay and observation |
| [Provider inventory](docs/provider-inventory.md) | Comparable host, native_sim, QEMU, Renode and coordinated SIL Kit evidence |
| [Demonstration guide](docs/demo.md) | Reproducible local walkthrough and evidence capture |
| [Requirements and status](requirements/README.md) | Approved baseline, candidate and current mapping |
| [Assurance](docs/assurance.md) | Evidence, safety, cybersecurity and release boundaries |

## Run the reference implementation

Install CMake 3.20+, a C17 compiler and Python 3.10+.

```sh
cmake -S . -B build
cmake --build build --config Debug
ctest --test-dir build -C Debug --output-on-failure
python tools/check_requirements.py
python tools/compose.py examples/thermal/composition.json
```

The reference thermal controller consumes temperature samples, validates time, sequence and quality, and emits a simulated demand. Four logical scenarios exercise nominal behavior and invalid observations. No physical actuator is connected. The [Zephyr port](ports/zephyr/README.md) runs the same portable logic using native execution facilities.

## Engineering scope

The repository includes executable composition, virtual ECU, recording, 3D observation, seeded scenario variation, ordered observation epochs, semantic signal mapping, plant-model, host measurement, incident reproduction, logical coordination and scoped evidence candidates. Their scope and dependencies differ; the presence of code or a passing workflow is not requirement acceptance, physical qualification or regulatory compliance.

The published [requirements 1.1.0](https://github.com/zarc-labs/ZARC/releases/tag/requirements-v1.1.0) remains authoritative. The [2.0.0 candidate](docs/requirements-v2/Z12.csv) is under review. Its [current mapping](requirements/CURRENT-IMPLEMENTATION.csv) distinguishes scoped implementation paths from unmapped obligations. See [remaining work](docs/remaining-work.md) for the next gates.

For changes, follow [CONTRIBUTING.md](CONTRIBUTING.md). ZARC is distributed under the [MIT license](LICENSE); see [third-party notices](THIRD_PARTY_NOTICES.md) for external components.
