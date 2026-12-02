<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Vehicle signal semantics

The narrow COVESA VSS 4.2 (MPL-2.0) candidate maps a synthetic BENCH speed in integer mm/s to Vehicle.Speed as exact decimal km/h strings. Its 0–100 m/s reference range is a local bound, not a VSS bound. Null invalid/unavailable values preserve quality and logical time. No timestamp synchronization or actuator mapping is provided.

Obtain the official generated nested JSON catalog from the [upstream release](https://github.com/COVESA/vehicle_signal_specification/releases/tag/v4.2); independently review its version, digest and provenance. No catalog is bundled. Unknown versions, unit/type changes and lossy conversions are rejected. The generic temperature sample has no established vehicle signal binding and is rejected.

Contract tests use a minimal synthetic catalog. The [plant mapping experiment](vss-plant.md) adds an official catalog candidate and quantized synthetic speed trajectory. Real vehicle semantic allocation, broader catalog verification and independent acceptance remain open.
