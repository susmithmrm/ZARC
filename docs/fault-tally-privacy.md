<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Purpose-limited synthetic diagnostic tally

ADOPT-029 preparation, not a product privacy policy or external data collection. The selected purpose is counting fault samples in the public synthetic thermal laboratory. The owner label is explicitly a fixture placeholder. Responsibility has not been allocated for a real deployment.

The evidence runner feeds actual C recorder output already checked against the fixed [reference lab oracle](reference-lab.md). A declared collector may propose fault samples for this purpose; out-of-scope proposals, no-fault samples and overflow are excluded. The bounded in-memory list stores only logical receipt time and fault code, not identifiers, temperatures, demand or frame sequence. A declared reviewer gets only the aggregate counts; a wrong role gets no view. The runner asserts successive counts of two, one and zero as logical-clock advancement drops expired entries from this list. These are sample counts, not distinct incidents. The retained artifact stores only the minimized fixture outcome and source identity, not raw frames.

Roles are internal caller labels, not authenticated principals. Logical expiration is not secure erasure or retention enforcement on stored copies. No anonymity, legal compliance, customer data use or fleet telemetry is asserted. An authorized product/data owner and privacy reviewer must first agree applicable jurisdiction, exact data inventory and purposes, roles and retention/deletion mode, and verify those decisions on representative storage/exports. Actual host-facing export and provisioning are separate (HOST-014). ADOPT-029 remains open.
