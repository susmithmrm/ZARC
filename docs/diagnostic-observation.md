<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Local diagnostic observation policy

SVC-015/025/026: map declared reference fault observations to synthetic event identities, qualify by bounded consecutive observations, age on healthy observations, saturate occurrence count, retain numeric freeze frame only when storage is enabled, preserve observed fault when qualification is disabled or invalid, report stale/unknown as unavailable, and derive dependent observation-only function availability. Actual host nominal/stale recordings and synthetic edge sequences exercise the policy. No DTC standard, UDS service, physical inhibit, retained persistence or qualified event manager is claimed. Native diagnostic providers and independent HIL remain open.
