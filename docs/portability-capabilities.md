<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Reference target capabilities

PL-007 candidate: the thermal-reference inventory distinguishes native board builds, isolated simulator integration, and external recorded-observation interoperability. It records capability scope and unresolved or unsupported combinations. The native classification names the use of Zephyr's native target interfaces, not successful execution on a board. SIL Kit's recorded observation transport is not local execution. The referenced paths describe executable reference workflows; this gate does not rerun or authenticate them.

    python tools/portability_capabilities.py
    python tools/portability_capabilities.py --target nucleo_f446re --require REFERENCE_BUILD
    python tools/portability_capabilities.py --target nucleo_f446re --require PHYSICAL_EXECUTION

The third command produces a structured refusal and exits 1. Required OPEN and NOT_PROVIDED capabilities both block the request. Passes only match a documented reference scope. Unknown targets and incomplete or contradictory manifests are refused; nothing in this reference gate grants product admission or earns formal acceptance.
