# Zephyr Automotive Real-Time Control (ZARC)

ZARC is an open engineering foundation for vehicle software that must remain dependable across different processors, suppliers, operating environments and vehicle lifetimes. It uses native operating-system services rather than introducing another kernel.

The engineering objective is to reduce lifecycle costs while preserving timing, isolation, local authority and recoverability. ZARC uses native Zephyr for embedded real-time execution and keeps portable function logic and typed contracts independent of the runtime.

The [published Z12 requirements baseline](https://github.com/zarc-labs/ZARC/releases/tag/requirements-v1.1.0) governs this implementation. The [branch-local proposals](requirements/README.md) record design ideas and candidate evidence.

## Engineering entry points

- [System architecture](docs/architecture.md): responsibilities, boundaries and deployment patterns.
- [Requirements and design proposals](requirements/README.md)
- [Composition model](docs/composition.md): typed contracts, exact package resolution and deterministic single-node plans.
- [Interface rules](docs/contracts.md): semantics for data, authority, time and resources.
- [Assurance and release](docs/assurance.md): evidence, safety, security and lifecycle obligations.
- [Comparative evaluation](docs/evaluation.md): reproducible experiments and decision criteria.
- [Delivery sequence](docs/delivery.md): implementation and admission gates.
- [Contributing](CONTRIBUTING.md): engineering and review rules.

## Build the reference experiment

Requires CMake 3.20 or newer, a C17 compiler and Python 3.10 or newer.

```sh
cmake -S . -B build
cmake --build build --config Debug
ctest --test-dir build -C Debug --output-on-failure
python3 tools/check_requirements.py
python3 tools/compose.py examples/thermal/composition.json
```

The reference program models a temperature-controlled fan in memory. It does not communicate with a vehicle or drive a physical output. Its tests exercise bounded data handling, hysteresis, time validation and fault containment. The Zephyr application in [ports/zephyr](ports/zephyr/README.md) runs the same experiment using native thread timing.

## Scope of evidence

This branch contains a system design, deployment compiler and initial executable experiment. Current evidence covers host composition and thermal behavior. Hardware admission, independent assessment and competitive measurements remain open.

ZARC is licensed under MIT. See [LICENSE](LICENSE).
