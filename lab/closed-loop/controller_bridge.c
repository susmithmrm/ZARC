// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
/* Fixed, single-instance host experiment bridge; no device access. */
#include "zarc/control.h"
#include <stdint.h>
static zarc_thermal state;
int zarc_loop_reset(void)
{
    return zarc_thermal_init(&state, (zarc_thermal_config){25000,40000,20}) ? 1 : 0;
}
uint32_t zarc_loop_step(uint64_t generation, int32_t temperature_mc, uint32_t quality)
{
    if (generation > 10000u || quality > 1u) return UINT32_MAX;
    uint64_t now=generation*10u;
    zarc_temperature sample={.sequence=generation,.measured_ms=now,
        .temperature_mc=temperature_mc,.quality=(zarc_quality)quality};
    zarc_thermal_result result=zarc_thermal_step(&state,&sample,now);
    return ((uint32_t)result.fault << 16) | result.simulated_demand_permille;
}
