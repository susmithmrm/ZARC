// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
#include "zarc/control.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(int argc, char **argv)
{
    if (argc != 2 || (strcmp(argv[1], "40000") != 0 && strcmp(argv[1], "42000") != 0)) {
        return EXIT_FAILURE;
    }
    const int32_t threshold = strcmp(argv[1], "40000") == 0 ? 40000 : 42000;
    const int32_t sequence[] = {24000, 41000, 43000, 24000};
    zarc_thermal state;
    if (!zarc_thermal_init(&state, (zarc_thermal_config){25000, threshold, 20})) {
        return EXIT_FAILURE;
    }
    for (size_t i = 0; i < sizeof sequence / sizeof *sequence; ++i) {
        const uint64_t logical_time = (uint64_t)i * 10u;
        const zarc_temperature sample = {(uint64_t)i, logical_time, sequence[i], ZARC_QUALITY_VALID};
        const zarc_thermal_result result = zarc_thermal_step(&state, &sample, logical_time);
        if (result.fault != ZARC_FAULT_NONE) {
            return EXIT_FAILURE;
        }
        printf("%u\n", (unsigned)result.simulated_demand_permille);
    }
    return EXIT_SUCCESS;
}
