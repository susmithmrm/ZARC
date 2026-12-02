<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Scoped evidence exchange and correlation

These candidate contracts preserve the distinction between an evidence producer, a local integrity check, a recipient-declared decision and formal independent acceptance.

## 1 · Manifest and integrity

ZARC-ENG-006. The [scoped evidence tool](../tools/scoped_evidence.py) creates a manifest with producer, source revision, scope, method, assumptions and bounded named entries. AVAILABLE entries declare byte length and digest. WITHHELD entries explicitly carry no payload or digest.

The verifier needs an independently supplied expected manifest digest and a trusted local evidence directory. It checks exact manifest identity, scope, inventory and payload integrity. An unavailable item remains UNAVAILABLE; a matching digest is reported as INTEGRITY_MATCH. Neither is authentication or proof of the origin's authority.

## 2 · Recipient declaration

ZARC-ENG-009. The recipient record links a declared ACCEPT, REJECT or DEFER decision to the exact verification-report digest and authority reference. The report must have a valid, nonempty inventory; unavailable material blocks a scoped ACCEPT declaration. The tool does not verify the recipient's authority, perform independent review or change the source decision.

## 3 · Conservative physical correlation contract

ZARC-ENG-012. The [correlation tool](../tools/physical_correlation.py) requires a predeclared condition, unit, fixture, instrument, stimulus, tolerance and uncertainty. Compare exact aligned logical samples with matching units and stimulus identity. For absolute difference d, tolerance t and uncertainty u:

| Classification | Rule |
|---|---|
| WITHIN_GUARD_BAND | d + u ≤ t |
| OUTSIDE_TOLERANCE | d − u > t |
| INDETERMINATE | All other cases |

The fixture exercises the classification logic using synthetic input. Calibration, uncertainty justification, physical origin, signatures and independent acceptance are external decisions.

Run the scoped_evidence_contract CTest case or [dedicated workflow](../.github/workflows/scoped-evidence.yml). See [assurance](assurance.md) and [physical target preparation](physical-build-candidates.md) for the applicable decision boundaries.
