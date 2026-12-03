<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# In-process thermal state handoff

ENG-037 candidate: the same passive thermal controller continues from a versioned, field-wise image in a second slot. This single-threaded host fixture first pauses the original owner. Neither slot may publish a result until the target is activated or rollback restores the original owner. The staged image must match retained state and the current handoff identity. Activation rechecks a declared destination authority, sample dependency, workspace, compatible configuration and logical transition budget. Workspace size counts the resident fixture and exported image; it is not a measured stack or high-water bound.

The positive case matches uninterrupted simulation, including a hysteresis-band sample that depends on prior state. Refusals cover stale images, changed schema or state, incompatible configuration, unavailable prerequisites, insufficient declared workspace, clock rollback and deadline exhaustion. Failed activation leaves both slots inactive until pre-activation rollback; rollback retains the original fault/sequence/timing state. The fixture does not roll back an already activated destination.

Run the [host workflow](../.github/workflows/thermal-relocation-fixture.yml) or:

    cc -std=c99 -pedantic -Wall -Wextra -Werror -O2 -Iinclude -Iexamples/thermal \
      src/control.c examples/thermal/relocation_fixture.c tests/relocation_fixture_test.c \
      -o /tmp/zarc-relocation-test
    /tmp/zarc-relocation-test

This is a serialized same-process candidate, not cross-controller migration, a scheduler, wire or storage format, authenticated authority, measured execution timing, or approved recovery. Independent allocated integration and physical evidence remain open. No equipment or actuator is connected.
