/* SPDX-License-Identifier: MIT */
#include "zarc/control.h"
static zarc_thermal state;
static uint64_t sequence;
void zarc_reset(void) {
    sequence = 0;
    (void)zarc_thermal_init(&state, (zarc_thermal_config){30000, 40000, 20});
}
uint32_t zarc_step(int32_t mc, int32_t quality) {
    const uint64_t n = sequence++;
    zarc_temperature sample = {n, n * 10u, mc, quality == 1 ? ZARC_QUALITY_VALID : ZARC_QUALITY_INVALID};
    zarc_thermal_result result = zarc_thermal_step(&state, &sample, n * 10u);
    return ((uint32_t)result.fault << 16) | result.simulated_demand_permille;
}
