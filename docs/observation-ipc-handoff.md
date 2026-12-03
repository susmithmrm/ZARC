<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Bounded local observation buffer handoff

Candidate ZARC-NET-006 evidence: a host fixture hands an exact 13-byte
observation to a separate native C process using an anonymous Linux shared
buffer. An eight-byte little-endian fixture epoch precedes the existing
five-byte observation codec. The producer fills and seals the buffer before
passing its descriptor, relinquishes its own descriptor, and only then
signals the consumer. The consumer verifies all required kernel seals and
the exact length, maps read-only, closes its descriptor, and releases the
mapping when finished.

A native C recording supplies the two synthetic observations. Separate
consumer processes verify two epochs, preserving the quality flag even when
invalid. A previous epoch or unsealed buffer yields no observation. No
recorded value implies physical state, and there is no control path.
The evidence report keeps recording/executable identities and the dispositions.

Use the Linux system Python with its native `fcntl` seal constants for the fixture.

This is one immutable host handoff, not a continuous queue, mailbox, PCIe or
vendor IPC implementation. It shows a fresh consumer process plus explicit
epoch checking in the local fixture, not production restart arbitration or
recovery. The selected binding, timing, real independent peer and formal
acceptance remain open.
