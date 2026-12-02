<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Native simulator observation stream

Run `python tools/live_reference.py PATH_TO_ZEPHYR_EXE --native ZEPHYR_COMMIT FROZEN_MANIFEST --scenario invalid`. Use a trusted local native_sim/native/64 build and clean checkout. The fixed scenario is selected by the local operator; the real native process runs all four scenarios. Emit selected scenario frames as received and validate the entire original native output, exact oracle, successful process exit, stable executable and manifest identity before completion. The existing browser validates schema 2 provenance. Fast execution may finish before a human sees intermediate frames; no paced wall-time, physical timing, actuator authority, or actual vehicle claim. Dedicated Chromium check runs on the native CI build. No new simulator.
