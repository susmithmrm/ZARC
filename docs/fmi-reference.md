<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# FMI 2.0 reference contract

The bounded co-simulation fixture uses [FMPy 0.3.26](https://pypi.org/project/FMPy/0.3.26/) and the official [Reference-FMUs v0.0.39](https://github.com/modelica/Reference-FMUs/releases/tag/v0.0.39) Dahlquist model. It solves x' = -x, x(0) = 1 over 0–1 s at fixed 100 ms communication intervals matching the model's Euler step.

Require error at most 1e-10 against (0.9)^n and at most 0.02 against exp(-t) over the 11 samples. A 10 ms fidelity claim is not supported. The contract test exercises archive, grid and oracle checks without loading native code.

Execute only a specifically reviewed model with approved source, license and artifact hash in an authorized disposable environment without secrets, network or production mounts. Native FMUs can execute code; archive checks are not a sandbox. The bounded runner interface is:

    python tools/fmi_reference.py Dahlquist.fmu APPROVED_SHA256 result.json

Use an external 60-second timeout. The [runtime workflow](../.github/workflows/fmi-runtime.yml) and [provider runtime guide](provider-runtime.md) describe the separate from-source execution candidate. Review actual workflow evidence, reset/error behavior, dependencies and coupled ECU integration separately. No conformity or qualification claim is made.
