<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Running reference observation

The local running observation mode executes the original C thermal function and publishes the resulting frames to the browser. It is different from replaying a completed recording. The input is still synthetic; there is no physical plant or vehicle authority.

On Linux, build the paced reference from a clean checkout after creating build/:

    cc -std=c17 -DZARC_PACED_REFERENCE -Iinclude src/control.c examples/thermal/record.c -o build/zarc_record_paced

Install the browser dependencies in lab/twin as described in [recorded observation](twin-reference.md), then from the repository root:

    python tools/live_reference.py build/zarc_record_paced --scenario invalid

Open http://127.0.0.1:8766/ and start the experiment using the observation control. The original controller executes once per emitted generation; a 200 ms wall-clock delay is for demonstration while logical time advances 10 ms per step.

Success is emitted only after process exit, stable executable digest, frame validation and exact oracle comparison. Incomplete runs are provisional; interruption marks data unavailable. A new execution creates a new identity and cannot resume an earlier one.

The service is loopback-only, bounded to one client at a time, fixed operator-selected scenario and bounded process/output. It is not authenticated or suitable for remote or production use. The [browser CI](../.github/workflows/twin-browser.yml) includes end-to-end rendering and retained completion tests. Physical feedback, calibrated geometry and independent acceptance remain open.
