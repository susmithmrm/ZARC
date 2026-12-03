<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Exact host deployment-unit candidate

PL-025 preparation. A clean Release CMake build of the software-only thermal
recorder provides an actual executable and its static controller library.
The extractor reads the CMake File API to verify the two target kinds,
dependency relation and exact produced files, then binds both output hashes
to the source commit and declared fixture policy hash. The archive is an
input to the executable, not an independently replaceable runtime module.

```sh
mkdir -p build
python tests/test_deployment_unit_inventory.py
python tools/deployment_unit_inventory.py tests/fixtures/host-deployment-policy.json build/deployment-unit
```

The candidate declaration requires ownership roles and offline whole-file
replacement, explicit local replay activation and exact prior executable
recovery. These are policy declarations, not performed operations, releases,
permissions, or accountable owner sign-off. The parser rejects missing owner
or policy, a new unreviewed install target, an unsupported deployment type
or changed dependency scope. The collector does not install, activate,
replace or recover anything.

Firmware, bootloaders, provider binaries, application configuration,
calibration, models and other host targets are outside this fixture, not
declared absent in the product. Approved lifecycle policy, real affected
deployment units, accountable owner confirmation, replacement and recovery
execution and independent review remain open.
