# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Fixed-memory synthetic score-distribution monitor and deterministic replay."""
import json

WINDOW = 16
THRESHOLD = 8
EXPECTED_HIGH = 4
MAX_SAMPLES = 2**32 - 1


class Monitor:
    def __init__(self):
        self.seen = 0
        self.count = 0
        self.high = 0

    def offer(self, confidence):
        if type(confidence) is not int or not 0 <= confidence <= 1000:
            raise ValueError("confidence must be integer permille")
        if self.seen >= MAX_SAMPLES:
            raise ValueError("session exhausted")
        self.seen += 1
        self.count += 1
        self.high += confidence >= 800
        if self.count < WINDOW:
            return None
        deviation = abs(self.high - EXPECTED_HIGH)
        report = {"sample": self.seen, "samples_in_window": WINDOW,
                  "high_scores": self.high, "deviation_count": deviation,
                  "drift": deviation >= THRESHOLD}
        self.count = self.high = 0
        return report


def replay():
    monitor = Monitor()
    nominal = (900, 600, 600, 600) * 4
    shifted = (900, 900, 900, 600) * 4
    summaries = []
    for value in nominal + shifted + nominal:
        item = monitor.offer(value)
        if item is not None:
            summaries.append(item)
    return {"scope": "SYNTHETIC_OFFLINE_SCORE_REPLAY", "window": WINDOW,
            "threshold": THRESHOLD, "expected_high": EXPECTED_HIGH,
            "summaries": summaries, "shift_started_at_sample": 17,
            "detection_delay_samples": next(r["sample"] - 16 for r in summaries if r["drift"]),
            "raw_samples_retained_by_monitor": 0, "qualification_asserted": False}


if __name__ == "__main__":
    print(json.dumps(replay(), sort_keys=True, indent=2))
