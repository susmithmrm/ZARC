<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Typed historical engineering measurement view

Candidate ZARC-SVC-014 evidence: a local versioned profile describes and reads
an explicit subset of recorded C fixture values. Measurement readers see
temperature, fixture quality and logical time. Timing readers see only logical
time. The temperature is nullable: invalid fixture quality yields no value,
not zero or a current measurement. Every response distinguishes historical
observation from control or calibration; calibration is unallocated and the
CLI offers no write or calibration operation.

The declared roles are caller labels in a trusted local fixture, not
identity authentication or deployment authority. The scope and validated
recording identities support reproduction. A good fixture quality code is
not proof that the controller accepted the sample or that a physical
measurement exists.

CI generates the native C invalid-input trace, then an independent Node.js
caller exercises the Python CLI's typed discovery and read behavior. This is
not XCP, A2L, an approved production measurement profile, independent human
review or evidence for calibration. Approved client, allocation and
selected-provider cases remain open.
