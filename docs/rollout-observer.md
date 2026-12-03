<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Offline rollout observation fixture

ZARC-ENG-033 and ZARC-HOST-015 preparation. Replay this repository's benign
synthetic cohort to practice separating observations from decisions:

```sh
python tools/rollout_observer.py tests/fixtures/rollout-observer.json
python tests/test_rollout_observer.py
```

Staging does not invent an installed identity. Installation is unaccepted until
a separate fixture review of the same installed identity records healthy and
compatible outcomes. A mismatched installed identity, unsuccessful review, or
unavailable unit latches a simulated pause. New staging is blocked while
existing in-flight observations remain visible. A recovered unit must report the
fixture-declared recovery identity and a separate healthy, compatible disposition;
recovery does not clear the cohort pause. An unavailable unit reports no current
identity even when a last historical observation is retained.

This is an offline fixed-policy reference, not a coordinator, rollout service,
update API, authorization check, compatibility qualification or recovery engine.
The journal records caller-supplied synthetic facts, not authenticated target
state. It performs no device or network operations, changes no deployment, and
makes no formal acceptance claim. Actual external-coordinator integration,
approved artifact/health/compatibility criteria, and independent verification
remain open.
