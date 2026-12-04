// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
#include "zarc/control.h"
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>

#define CHECK(condition) do { \
    if (!(condition)) { fprintf(stderr, "line %d: %s\n", __LINE__, #condition); return false; } \
} while (0)

static const zarc_thermal_config good_config = {25000, 40000, 20};

static bool record(const char *id, zarc_thermal_result result,
                   zarc_fault expected_fault, unsigned expected_demand)
{
    CHECK(result.fault == expected_fault && (unsigned)result.simulated_demand_permille == expected_demand);
    printf("%s fault=%d simulated_demand_pm=%u\n", id, (int)result.fault,
           (unsigned)result.simulated_demand_permille);
    return true;
}

static zarc_temperature sample(uint64_t seq, uint64_t time, int32_t temperature, zarc_quality quality)
{
    return (zarc_temperature){seq, time, temperature, quality};
}

static bool startup(void)
{
    zarc_thermal state = {0};
    const zarc_temperature valid = sample(10, 0, 24000, ZARC_QUALITY_VALID);
    CHECK(record("startup-before-init", zarc_thermal_step(&state, &valid, 0), ZARC_FAULT_CONFIGURATION, 1000));
    CHECK(!zarc_thermal_init(&state, (zarc_thermal_config){40000, 25000, 20}));
    CHECK(record("startup-bad-config", zarc_thermal_step(&state, &valid, 0), ZARC_FAULT_CONFIGURATION, 1000));
    CHECK(zarc_thermal_init(&state, good_config));
    CHECK(record("startup-missing-first-sample", zarc_thermal_step(&state, NULL, 0), ZARC_FAULT_MISSING, 1000));
    CHECK(record("startup-latch-remains", zarc_thermal_step(&state, &valid, 0), ZARC_FAULT_MISSING, 1000));
    return true;
}

static bool logical_reset(void)
{
    zarc_thermal state;
    const zarc_temperature first = sample(50, 100, 24000, ZARC_QUALITY_VALID);
    const zarc_temperature bad = sample(51, 110, 24000, ZARC_QUALITY_INVALID);
    const zarc_temperature next = sample(52, 120, 24000, ZARC_QUALITY_VALID);
    const zarc_temperature restarted = sample(0, 0, 24000, ZARC_QUALITY_VALID);

    CHECK(zarc_thermal_init(&state, good_config));
    CHECK(record("old-session-valid", zarc_thermal_step(&state, &first, 100), ZARC_FAULT_NONE, 0));
    CHECK(record("old-session-invalid-quality", zarc_thermal_step(&state, &bad, 110), ZARC_FAULT_QUALITY, 1000));
    CHECK(record("old-session-latch-remains", zarc_thermal_step(&state, &next, 120), ZARC_FAULT_QUALITY, 1000));
    CHECK(!zarc_thermal_init(&state, (zarc_thermal_config){25000, 40000, 0}));
    CHECK(record("reset-bad-config-stays-refused", zarc_thermal_step(&state, &restarted, 0),
                 ZARC_FAULT_CONFIGURATION, 1000));
    CHECK(zarc_thermal_init(&state, good_config));
    CHECK(record("reset-new-session-fresh-valid", zarc_thermal_step(&state, &restarted, 0), ZARC_FAULT_NONE, 0));
    return true;
}

int main(void)
{
    return startup() && logical_reset() ? EXIT_SUCCESS : EXIT_FAILURE;
}
