<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Retained thermal trace investigation comparison

Candidate ZARC-OUT-009: use the same local native C trace for two predeclared
scripted workflows. The stale-input discrepancy is a synthetic bench fixture,
not a real incident. The named caller purpose and field allowlist apply to both
paths. Workflow input is limited to the approved field projection, and the
report includes its digest and field names, not observation values.

- **thermal-stale-checklist-v1**: inspect logical observation time, reported sample
  time, input quality and fault code. Generation 3 must exceed the fixture's 20 ms
  age bound with code 7, with code 7 observed again at generation 4. Other
  scenarios are outside this narrow checklist.
- **thermal-fixed-v1**: use the existing versioned package and fixed scenario
  matcher for nominal, stale, invalid and duplicate cases. Run the identified
  scenario again on the same recorded binary and require the same build and frames.

Retain a stale trace, compare it with all synthetic fields approved, and repeat
with the sample timestamp withheld. Both paths must distinguish the known case
with full inputs and report the missing timestamp in the reduced case. Nominal
tests check that the narrow comparator does not produce a stale match.
The CI artifacts retain the explicitly synthetic input and the comparison
reports. They do not authenticate a caller or approve use of field data.

The comparison starts after validated capture and field projection. It retains
six scripted timings per path with alternating execution order and per-path
missing-field reports. The paths perform different checks; their elapsed times
do not establish human time, productivity, real-time margins or an accepted
comparison across tools.

Run `python3 tests/test_investigation_comparison.py build/zarc_record` after
building the native reference on a clean checkout. Formal acceptance still
requires an independent engineer, approved observation and scenario package,
and an agreed representative comparator.
