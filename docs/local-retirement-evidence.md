<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Disposable host retirement evidence

ASR-027 preparation. A newly created temporary fixture contains a separate
synthetic observation, an ephemeral local token, and a binding to the token
fingerprint. The wrong unit must be refused without mutation. In the exact
fixture scope, register a local revocation marker and remove the selected
files; retain only a digest disposition and the local marker. The previous
credential still held by the test caller must fail local lookup. A distinct
second unit and its data must remain unchanged.

```sh
python tests/test_local_retirement_evidence.py
python tools/local_retirement_evidence.py
```

The test creates and removes only its private disposable fixtures. It does
not accept external targets, contact a credential service or retain token
bytes. Actual path absence is not evidence of media erasure, backup deletion,
or fleet-wide revocation. Verify transfers separately. The accountable
policy owner must approve actual data classifications, retention/deletion
rules, identity/credential disposal authority, excluded replicas and physical
methods. No product or release approval follows.
