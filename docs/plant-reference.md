<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Synthetic plant and mechanical reference

Run the software-only plant:

    python tools/reference_plant.py --steps 1000 --force-n 500

The mechanical equation is m dv/dt = F - bv. Motor electrical draw derives from mechanical work and efficiency; drag and efficiency losses heat a lumped thermal mass exchanging heat with fixed ambient. A 10 ms explicit thermal step is within the declared reference stability bound. The balance tracks battery energy, kinetic energy, excess thermal energy and accumulated ambient heat against initial energy.

These illustrative SI parameters are not a calibrated vehicle, tire, battery chemistry, power electronics or actuator model.

The optional upstream Project Chrono 9.0.0 Python reference uses a zero-gravity free body and compares position/velocity to the analytic trajectory:

    python tools/chrono_reference.py build/chrono.json

Use a reviewed upstream environment; see [Chrono system API](https://api.projectchrono.org/9.0.0/simulation_system.html). The separate [provider runtime candidate](provider-runtime.md) implements a mechanical-to-synthetic-energy coupling, with numerical residuals and explicit scope. The [VSS plant mapping](vss-plant.md) covers a single speed signal. Full coupled ECU/FMI/Chrono simulation and physical calibration remain open. Review actual CI artifacts and dependency identities; no physical acceptance is inferred.
