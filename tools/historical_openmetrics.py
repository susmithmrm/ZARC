# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Export one synthetic historical sample as a scoped OpenMetrics text artifact."""

import argparse
from decimal import Decimal
from pathlib import Path

from lab_recording import load, require, validate
from reference_lab import verify_oracle

PROFILE = "zarc-historical-openmetrics-v1"
PLACEMENT = "optional-host-offline"
AUTHORITY = "historical-read-only"
PROTOCOL = "OpenMetrics text 1.0.0"


def encode(record, generation, profile):
    require(profile == PROFILE, "unadmitted host metrics profile")
    validate(record)
    verify_oracle(record["frames"], record["scenario"])
    frames = record["frames"]
    require(type(generation) is int and 0 <= generation < len(frames), "unavailable generation")
    frame = frames[generation]
    fields = [("fixture_input_quality", str(frame["input_quality"])),
              ("observation_generation", str(frame["generation"]))]
    if frame["input_quality"] == 1:
        fields.append(("reported_temperature_celsius",
                       format(Decimal(frame["temperature_mc"]).scaleb(-3), "f")))
    rows = []
    for field, numeric in fields:
        name = "zarc_historical_" + field
        rows.extend((f"# TYPE {name} gauge", f'{name}{{mode="recorded-fixture"}} {numeric}'))
    return ("\n".join(rows) + "\n# EOF\n").encode("ascii")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--generation", type=int, required=True)
    parser.add_argument("--profile", required=True, choices=[PROFILE])
    args = parser.parse_args()
    payload = encode(load(args.recording), args.generation, args.profile)
    with args.output.open("xb") as target:
        target.write(payload)


if __name__ == "__main__":
    main()
