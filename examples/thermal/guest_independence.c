// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
#include "zarc/control.h"

#include <inttypes.h>
#include <stdio.h>
#include <string.h>

/* Private fixture input accepted only from the test parent. This separately
 * running process has no guest-control interface or device connection. */
int main(void)
{
    static const int32_t stimulus[] = {20000, 33000, 43000};
    zarc_thermal state;
    if (!zarc_thermal_init(&state, (zarc_thermal_config){25000, 40000, 20})) {
        return 2;
    }
    for (uint64_t generation = 0; generation < sizeof stimulus / sizeof stimulus[0]; ++generation) {
        char command[8];
        if (fgets(command, sizeof command, stdin) == NULL ||
                strcmp(command, "next\n") != 0) {
            return 2;
        }
        const uint64_t now = generation * UINT64_C(10);
        const zarc_temperature sample = {generation, now, stimulus[generation], ZARC_QUALITY_VALID};
        const zarc_thermal_result result = zarc_thermal_step(&state, &sample, now);
        printf("%" PRIu64 " %" PRId32 " %u %u\n", generation, sample.temperature_mc,
               (unsigned)result.simulated_demand_permille, (unsigned)result.fault);
        if (fflush(stdout) != 0) {
            return 2;
        }
    }
    return 0;
}
