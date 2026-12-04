# Contributing to ZARC

Start with a documented engineering problem, affected requirement IDs, alternatives, assumptions and proposed verification. Keep portable behavior separate from operating-system and physical-resource ownership. Prefer bounded interfaces, native facilities and explicit failure semantics.

Before opening a pull request, build the reference, run CTest and the requirements checker as described in [README.md](README.md). Provide nominal, boundary, invalid-input and applicable failure coverage. Retain source, toolchain, dependencies, configuration and raw evidence for any execution claim. Apply `ZARC-R3-GV-07` to changes to the [approved 5.0.0 baseline](https://github.com/zarc-labs/ZARC/releases/tag/requirements-v5.0.0). Record the versioned change request, affected requirements and allocations, verification impact, and owner decision. Publish approved changes under a new immutable release identity.

Review semantic compatibility, timing, concurrency, resource bounds, dependency licenses and failure propagation. Update the [documentation](docs/index.md) whenever the implementation or supported evidence changes. Build the public site with python tools/build_pages.py --output build/pages; inspect the result locally.

Never infer independent acceptance from test results or promote a configuration without accountable review. Respect third-party rights; avoid confidential supplier or vehicle data. Follow [SECURITY.md](SECURITY.md) for suspected vulnerabilities.
