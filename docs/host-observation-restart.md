<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Host observation validity after an abrupt restart

HOST-002 candidate. A local host subprocess adapts the existing observation
link through bounded standard-input frames and standard-output replies. It
keeps no persistence and exposes no network or control endpoint. At startup
there is no admitted observation epoch and no valid snapshot. A local hello
admits a newly generated process-scoped epoch; repeating it in that process
is idempotent and does not fabricate a snapshot.

The test kills a process with a complete observation, starts a new process,
and requires a distinct epoch plus a complete fresh snapshot. Old-epoch
observations are refused; an incomplete new-epoch generation does not restore
validity. It also checks malformed and over-limit request handling.

Run `python3 tests/test_host_observation_restart.py` on a Linux host. The fixture
exercises actual process death and stdio transport, not an actual vehicle host
or persistent store. The epoch is session correlation, not cryptographic
authentication or a defense against deliberately relabeling historical values.
Producer attestation, physical IPC, selected resource allocation and independent
integration approval remain open.
