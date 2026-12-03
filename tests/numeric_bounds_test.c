// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
#include "zarc/control.h"

#include <stdio.h>
#include <stdlib.h>

struct vector {
    const char *name;
    uint64_t sequence, measured, now;
    int32_t temperature;
    uint16_t demand;
    zarc_fault fault;
};

static const zarc_thermal_config config = {25000, 40000, UINT64_C(20)};

/* Expected outcomes are fixtures, not a second copy of the control algorithm. */
static const struct vector boundaries[] = {
    {"minimum", 0, 0, 0, -40000, 0, ZARC_FAULT_NONE},
    {"below minimum", 0, 0, 0, -40001, 1000, ZARC_FAULT_RANGE},
    {"minimum representation", 0, 0, 0, INT32_MIN, 1000, ZARC_FAULT_RANGE},
    {"maximum", 0, 0, 0, 125000, 1000, ZARC_FAULT_NONE},
    {"above maximum", 0, 0, 0, 125001, 1000, ZARC_FAULT_RANGE},
    {"maximum representation", 0, 0, 0, INT32_MAX, 1000, ZARC_FAULT_RANGE},
    {"equal maximum time", UINT64_MAX, UINT64_MAX, UINT64_MAX, 25000, 0, ZARC_FAULT_NONE},
    {"exact age at rollover boundary", 0, UINT64_MAX - 20, UINT64_MAX, 25000, 0, ZARC_FAULT_NONE},
    {"stale at rollover boundary", 0, UINT64_MAX - 21, UINT64_MAX, 25000, 1000, ZARC_FAULT_STALE},
    {"future at rollover boundary", 0, UINT64_MAX, UINT64_MAX - 1, 25000, 1000, ZARC_FAULT_FUTURE},
};

static const struct vector hysteresis_and_rollover[] = {
    {"exact off boundary", UINT64_MAX - 5, UINT64_MAX - 5, UINT64_MAX - 5, 25000, 0, ZARC_FAULT_NONE},
    {"below on boundary", UINT64_MAX - 4, UINT64_MAX - 4, UINT64_MAX - 4, 39999, 0, ZARC_FAULT_NONE},
    {"exact on boundary", UINT64_MAX - 3, UINT64_MAX - 3, UINT64_MAX - 3, 40000, 1000, ZARC_FAULT_NONE},
    {"above off boundary", UINT64_MAX - 2, UINT64_MAX - 2, UINT64_MAX - 2, 25001, 1000, ZARC_FAULT_NONE},
    {"exact off again", UINT64_MAX - 1, UINT64_MAX - 1, UINT64_MAX - 1, 25000, 0, ZARC_FAULT_NONE},
    {"last sequence", UINT64_MAX, UINT64_MAX, UINT64_MAX, 25000, 0, ZARC_FAULT_NONE},
    {"wrapped sequence", 0, UINT64_MAX, UINT64_MAX, 25000, 1000, ZARC_FAULT_SEQUENCE},
};

static int compare(zarc_thermal *state, const struct vector *expected)
{
    const zarc_temperature sample = {expected->sequence, expected->measured,
                                     expected->temperature, ZARC_QUALITY_VALID};
    const zarc_thermal_result result = zarc_thermal_step(state, &sample, expected->now);
    if (result.fault != expected->fault || result.simulated_demand_permille != expected->demand) {
        fprintf(stderr, "%s: fault %d expected %d; demand %u expected %u\n",
                expected->name, (int)result.fault, (int)expected->fault,
                (unsigned)result.simulated_demand_permille, (unsigned)expected->demand);
        return 0;
    }
    printf("PASS %s\n", expected->name);
    return 1;
}

int main(void)
{
    zarc_thermal state;
    for (size_t i = 0; i < sizeof boundaries / sizeof boundaries[0]; ++i) {
        if (!zarc_thermal_init(&state, config) || !compare(&state, &boundaries[i])) {
            return EXIT_FAILURE;
        }
    }
    if (!zarc_thermal_init(&state, config)) {
        return EXIT_FAILURE;
    }
    for (size_t i = 0; i < sizeof hysteresis_and_rollover / sizeof hysteresis_and_rollover[0]; ++i) {
        if (!compare(&state, &hysteresis_and_rollover[i])) {
            return EXIT_FAILURE;
        }
    }
    return EXIT_SUCCESS;
}
