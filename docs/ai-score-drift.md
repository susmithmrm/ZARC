<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Synthetic score drift replay

ADOPT-067 partial candidate. Run `python3 tools/ai_score_drift.py`. The constant-state monitor counts high scores in tumbling 16-sample windows. A versioned synthetic replay shifts from four high scores to twelve, reports the configured eight-count deviation at the shifted window boundary, then recovers. No raw samples retained by the monitor; only the finite demonstration report collects summaries. No device performance, statistical calibration, model modification or acceptance.
