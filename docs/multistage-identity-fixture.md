<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Two-stage identity handoff fixture

Run `python tests/test_multistage_identity_fixture.py`. This ENG-025 candidate compares two synthetic assembly-stage records. Each retains separate controller, component, firmware/configuration SHA-256, declared compatibility profile and update owner. The handoff names the two complete records and the declared upstream update owner. Missing or stale handoff, wrong actor, conflicting profile and nonseparate control produce unresolved evidence; inputs and findings remain inspectable. A matching fixture becomes ready for review, never approved. The designated external decision owner remains on the evidence.

Identifiers and digests are synthetic declarations; no signature authentication, actual build compatibility check, update action, approved retrofit authorization, legal allocation or final external decision is performed. Approved stage scope, integration evidence and an independent external review remain open; see TEC-007 for responsibility allocation.
