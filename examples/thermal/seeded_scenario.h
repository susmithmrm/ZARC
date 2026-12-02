// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
#ifndef ZARC_SEEDED_SCENARIO_H
#define ZARC_SEEDED_SCENARIO_H
#include "reference_scenario.h"

/* Identical deterministic benign inputs for host and native simulator. */
static inline zarc_temperature zarc_seeded_input(zarc_reference_scenario scenario,
                                                   size_t index, uint32_t *state)
{
    *state = *state * UINT32_C(1664525) + UINT32_C(1013904223);
    zarc_temperature sample = zarc_reference_input(scenario, index);
    const int32_t offset = (int32_t)(*state % 2001u) - 1000;
    sample.temperature_mc += index == 4u ? offset - 1000 : offset;
    return sample;
}
#endif
