<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Official catalog and plant trajectory

Candidate ZARC-ADOPT-019 uses the selected official [COVESA VSS v4.2](https://github.com/COVESA/vehicle_signal_specification/releases/tag/v4.2) generated JSON catalog. Record release metadata and observed digest; validate Vehicle.Speed type and unit. Quantize the synthetic plant trajectory to integer mm/s and retain every error (maximum 0.0005 m/s), logical time, authority and catalog digest. Exact round-trip and repeatability are required.

The [VSS plant workflow](../.github/workflows/vss-plant.yml) is distinct from the synthetic [mapping contract](vss-mapping.md). It covers one signal, not all VSS signals or actual vehicle binding. No upstream catalog is committed or redistributed. Observed digest is not independent integrity approval; review actual CI and catalog provenance before admission.
