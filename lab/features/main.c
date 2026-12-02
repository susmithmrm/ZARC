// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
#include "zarc/control.h"
#include <stdio.h>
#include <stdlib.h>
#ifdef ZARC_FIXTURE_OBSERVATION_TAG
const char *zarc_fixture_observation_tag(void);
#endif
int main(void)
{
    zarc_thermal state;
    if (!zarc_thermal_init(&state, (zarc_thermal_config){25000,40000,20})) return EXIT_FAILURE;
    zarc_temperature sample = {.temperature_mc=45000,.sequence=0,.measured_ms=0,.quality=ZARC_QUALITY_VALID};
    zarc_thermal_result result=zarc_thermal_step(&state,&sample,0);
    if(result.simulated_demand_permille!=1000u || result.fault!=ZARC_FAULT_NONE) return EXIT_FAILURE;
    puts("CORE_ORACLE_OK");
#ifdef ZARC_FIXTURE_OBSERVATION_TAG
    puts(zarc_fixture_observation_tag());
#endif
    return EXIT_SUCCESS;
}
