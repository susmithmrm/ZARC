<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Historical thermal C application migration candidate

ADOPT-038 preparation. Test one benign public C interface, `zarc/control.h`,
on the host. The fixture uses the actual recorder source at two pinned Git
revisions, before and after the optional pacing argument was introduced.
For each revision, the test builds the historical provider and exact-current
candidate provider as static archives. It then builds three application paths:

1. Historical recorder object with the historical archive.
2. Same historical object, linked to the candidate archive.
3. Unchanged historical recorder source, compiled against the candidate header
   and linked to the candidate archive.

Every path executes nominal, stale, invalid and duplicate cases, checks them
against the logical oracle and compares stdout byte digests. The public header
and symbol set must match the narrow profile. A change to this header stops the
check and calls for breaking-version/compatibility review rather than silently
approving a deprecation. CI records the exact source revisions and source blob
identities, scoped compiler and binary identities, and scenario observations
on GCC and Clang.

```sh
python tests/test_thermal_api_migration.py
python tools/thermal_api_migration.py --compiler gcc
python tools/thermal_api_migration.py --compiler clang
```

The two revisions are candidate baselines, not advertised releases or LTS
promises. A same-run relink is not general binary ABI compatibility across
toolchains, platforms, or deployed firmware. No physical update, customer
support commitment, approved deprecation policy, or release acceptance follows
from this check. Expanding or changing the profile requires selected support
pairs and accountable approval.
