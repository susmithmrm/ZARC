<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Closed-loop controller and Chrono fixture

The existing selected Chrono 9.0.0 provider advances a point mass at 10 ms. Its mechanical work, drag and efficiency loss feed a lumped thermal plant with a synthetic external heater. The original C thermal controller receives the model temperature, returns demand, and modifies only the simulated fan heat transfer and battery draw. Record independent logical hysteresis/fault checks, mechanical analytic tolerance and energy residual including external heater. Nominal runs twice; an invalid sample during the off interval must latch the fault and demand. Fixed locally built C bridge only, no arbitrary native inputs, no hardware action. This adds actual closed-loop virtual behavior but does not couple FMI or SIL Kit, or claim physical correlation or vehicle safety. All acceptance remains OPEN.
