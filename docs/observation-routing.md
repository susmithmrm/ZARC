<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Generated recorded-observation routing

ZARC-CON-022 candidate: [the local router](../tools/observation_route.py) generates canonical JSON from a bounded versioned route specification. The SHA-256 digest identifies the entire table; an offer or poll with another digest cannot deliver an observation. Route rules declare a sink, exact milli- to micro-degree scaling or identity conversion, a receipt age limit, recorded-only authority, queue capacity, and reject-new load policy. Tables contain between one and eight distinct local sinks. Only actual reference recording shapes and fixed scenario semantics from the native host or Zephyr reference are admitted by the validators; admission does not authenticate the submitter.

An offer fans one selected recorded temperature generation out to ready sinks. Unavailable input quality yields no value; overflow and expiry are visible. Start one sink to get a new local epoch and purge only its queue. Restart the source to purge all queued records while preserving each sink's epoch. No old source or sink epoch admits a new delivery. The caller supplies one monotonic local receipt clock. This is not a measurement-age guarantee, clock alignment or live status claim.

Reproduce the candidate with a clean checkout: `cmake -S . -B build && cmake --build build --parallel && python3 tests/test_observation_route.py build/zarc_record`. The golden fixture generates native C recording output and verifies two independent logical sink queues, not two physical or virtual networks. Service mapping, selected multi-network peers, operational freshness budgets, integration authority, and formal acceptance remain open.
