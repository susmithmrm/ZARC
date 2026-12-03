# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import hashlib
import json
import os
from pathlib import Path
import subprocess

from behave import given, when, then


@given('the "{scenario}" native recorder scenario')
def select(context, scenario):
    if scenario not in ("nominal", "stale", "invalid", "duplicate"):
        raise ValueError("unsupported fixed recorder scenario")
    context.zarc_replay_scenario = scenario


@when("I run the native recorder")
def record(context):
    binary = Path(os.environ["ZARC_SIL_RECORDER"]).resolve()
    raw = subprocess.check_output([str(binary), context.zarc_replay_scenario], timeout=5)
    if not 0 < len(raw) <= 16384:
        raise ValueError("recorder output limit")
    context.sha256 = hashlib.sha256(raw).hexdigest()
    context.frames = [json.loads(line) for line in raw.splitlines()]


@then('the demand is "{demand}" and the fault codes are "{faults}"')
def compare(context, demand, faults):
    actual_demand = [f["simulated_demand_permille"] for f in context.frames]
    actual_faults = [f["fault"] for f in context.frames]
    expected_demand = [int(x) for x in demand.split(",")]
    expected_faults = [int(x) for x in faults.split(",")]
    assert all(type(x) is int for x in [*actual_demand, *actual_faults]), "non-integer recorder output"
    assert (actual_demand, actual_faults) == (expected_demand, expected_faults), "logical vectors differ"
    result = {"scenario": context.zarc_replay_scenario, "sha256": context.sha256,
              "demand": actual_demand, "faults": actual_faults}
    with Path(os.environ["ZARC_SIL_TRACE"]).open("a", encoding="utf-8") as file:
        file.write(json.dumps(result, sort_keys=True) + "\n")
