<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Native kernel thread inventory candidate

RT-002 / RT-019 preparation: Zephyr native_sim enumerates the kernel thread
list before creating a fixture worker, while the named worker is alive, and
after its synchronized exit. It compares object identity, name, priority and
lifetime for the worker and captures the declared stack capacity. The callback
does bounded work without blocking, allocating, or printing under the kernel's
thread-list lock. The test refuses to silently truncate the snapshot.

CI reconciles emitted records against a separate expectation, keeps unmatched
rows visible, and retains exact source and provider identities, frozen Zephyr
manifest, native configuration, ELF symbols, executable digest and raw output.
Use `python3 tests/test_native_context_inventory.py` for verifier regressions.
Build `ports/zephyr/context_inventory` with `west build -b native_sim/native/64`
in the pinned Zephyr 4.2 workspace to run the fixture.

This is inventory tooling, not runnable-context admission. The observed list
contains living kernel threads, not a scheduler trace of runnable states. It
does not enumerate ISRs, callbacks, historical lifetimes or target-specific
vendor contexts. Fixture deadlines and blocking allocations are deliberately
unallocated; kernel rows are not approved or excluded. Product coverage,
allocation, measured bounds, physical execution and independent review remain open.
