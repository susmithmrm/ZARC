<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Seeded scenario variation and observation epochs

## Deterministic host stimulus (ZARC-ADOPT-047)

The host C executable varies the four fixed thermal scenarios with a versioned uint32 linear congruential generator. Temperatures stay within the original threshold classes. The Python verifier independently calculates inputs, validates actual C frames and checks demand and fault against the fixed oracle. Record the seed, exact source revision and binary digest. The runner requires a clean tracked checkout.

From the repository root on Linux:

    mkdir -p build/seeded
    cc -std=c17 -Wall -Wextra -Wpedantic -Werror -Iinclude src/control.c examples/thermal/seeded.c -o build/seeded/reference
    python tests/test_seeded_epoch.py build/seeded/reference
    python tools/seeded_reference.py build/seeded/reference 1 nominal

The tests repeat nominal, stale, invalid and duplicate for seeds 0, 1 and 4294967295. The [workflow](../.github/workflows/seeded-epoch.yml) retains JSON outputs. The variation is narrow; the [fixed provider inventory](provider-inventory.md) remains separate. Cross-provider seeded execution, calibrated stimuli and physical comparison are open.

## Ordered observation (ZARC-TEC-013)

The [receiver](../tools/ordered_observation.py) accepts explicitly admitted local epochs with 32 lowercase hexadecimal characters. It rejects unadmitted and retired epochs, duplicate/decreasing sequence and decreasing logical time; sequence/time are bounded uint64 values, with wrap forbidden in a session. The receiver maintains a bounded set of retired epochs (64). A new admitted epoch resets the ordering state.

Admission is a caller responsibility, not identity authentication, persistence or physical-resource permission. This reference contract does not establish a deployed distributed clock or replay-protection service. Both candidates require independently reviewed evidence and do not close acceptance.
