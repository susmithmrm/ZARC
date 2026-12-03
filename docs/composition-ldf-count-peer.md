<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Offline LDF count frame comparison

ADOPT-044 preparation: a hand-written synthetic LIN 2.0 LDF is parsed by [upstream ldfparser 0.26.0](https://pypi.org/project/ldfparser/0.26.0/). The migration comparison selects one fixed-size unsigned count and verifies all 256 payload values using the external parser's encode/decode and the ZARC typed count fixture. Its publisher, subscription, raw layout and initial value are checked before the [composition validator](../tools/compose.py) is called. Target invariants such as quality, clocks, maximum age and resource limits are explicitly declared example values, not imported from the LDF.

The [Linux x86-64/Python 3.12 workflow](../.github/workflows/ldf-count-peer.yml) installs exact wheel versions and hashes, runs the checks, and retains resolved composition, source hash, representative payloads and tool versions. The existing synthetic DBC evidence is separate. This does not transmit a LIN frame, verify checksum/PID/bus timing, handle arbitrary LDF formats, run licensed or OEM ARXML, or demonstrate staged deployment and fallback at an independent integrator. Those obligations remain open.
