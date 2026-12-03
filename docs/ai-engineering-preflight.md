<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Offline AI tool preflight fixture

ENG-023 candidate scope: test a synthetic public input against a narrow policy that also rejects a designated synthetic restricted input and unknown paths. A dry-run approval binds one reviewer fixture, purpose, destination, policy, expiry, exact Git commit/path and file SHA-256. Denied data scopes are rejected before reading the tracked artifact. The positive decision records scoped fixture review metadata and emits neither the artifact bytes nor any external authorization.

Run `python3 tests/test_ai_engineering_preflight.py`. The CLI regression creates a Git repository containing both synthetic inputs, proves checks use exact committed bytes rather than the modified working copy, and proves restricted inputs are blocked even when a supplied approval file is absent. The CI retains the exact checkout identity and test log.

No network path, real reviewer verification or approval, tenancy/provider verification, AI processing, production confidentiality policy, policy assessment or independent acceptance. The location and reviewer are fixture labels; the positive fixture decision is not evidence that any actual data can be shared.
