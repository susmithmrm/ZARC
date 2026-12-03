<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Seeded coordinated SIL Kit candidate

The existing coordinated sensor and ECU processes use the same shared seeded C generator as the host and Zephyr virtual fixtures. The sensor publishes actual seeded messages and the ECU uses received observations only. Execute the three fixed seeds across four benign scenarios, twice each; compare all sixty logical frames per repetition with the independently checked host C oracle and the expected upstream virtual time grid. Retain the source revision, provider/participant/host binary identities and raw logs. The original fixed-scenario combined workflow stays unchanged. No physical network, timing, random coverage, same-run all-seeded reconciliation or qualification is claimed.
