// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
/* Neutral host fixture; receives one separately compiled synthetic application. */
#include "zarc/control.h"
#include <stdio.h>
#include <stdlib.h>

zarc_thermal_config supplier_fixture_config(void);
const char *supplier_fixture_marker(void);

int main(void)
{
    zarc_thermal state;
    if (!zarc_thermal_init(&state, supplier_fixture_config())) {
        return EXIT_FAILURE;
    }
    const int32_t temperatures[] = {24000, 41000, 43000, 24000};
    printf("%s\n", supplier_fixture_marker());
    for (size_t i = 0; i < sizeof temperatures / sizeof *temperatures; ++i) {
        const uint64_t time = (uint64_t)i * 10u;
        const zarc_temperature sample = {(uint64_t)i, time, temperatures[i], ZARC_QUALITY_VALID};
        const zarc_thermal_result result = zarc_thermal_step(&state, &sample, time);
        if (result.fault != ZARC_FAULT_NONE) {
            return EXIT_FAILURE;
        }
        printf("%u\n", (unsigned)result.simulated_demand_permille);
    }
    return EXIT_SUCCESS;
}
