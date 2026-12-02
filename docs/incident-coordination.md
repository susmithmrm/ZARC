<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Incident reproduction and logical coordination

These two in-memory contracts support engineering investigation without introducing vehicle command authority or a new simulation engine.

## Purpose-limited incident reproduction

Candidate trace: ZARC-ENG-015 and ZARC-ENG-016. The [incident tool](../tools/incident_regression.py) accepts a synthetic incident identifier, bounded observations and an explicit allowlist of approved numeric fields. It copies only allowed fields and reports missing fields. A unique exact match to the fixed nominal, stale, invalid or duplicate regression is reported as MATCHED_FIXED_REGRESSION; otherwise the result is UNRESOLVED.

Caller approval, lawful use, authentic field provenance and protection of the supplied incident identifier remain external responsibilities. A regression match does not establish a vehicle incident cause.

## Logical coordination

Candidate trace: ZARC-ENG-013. The [coordinator](../tools/logical_coordinator.py) admits a fresh epoch, a fixed step and a bounded named participant inventory. Each report must match the current epoch and step. READY marks a participant ready; UNAVAILABLE remains non-ready and may later become ready during the same step. Advance is refused until every participant is ready.

| Report field | Meaning |
|---|---|
| missing | All participants that are not ready, retained for compatibility |
| unavailable | Participants that explicitly reported unavailable at this step |
| not_reported | Participants that have not yet reported a status |
| ready | True only when every participant is ready |

New steps reset the report inventory; retired epochs cannot be admitted again in the bounded session. This contract does not establish clock synchronization, distributed delivery, persistence, authentication or actual scheduling.

## Verification

Run the incident_coordination CTest case or inspect the [dedicated workflow](../.github/workflows/incident-coordination.yml). Fixtures are synthetic; the [coordinated SIL Kit](silkit-coordinated.md) execution is distinct provider evidence. No qualification or acceptance is asserted.
