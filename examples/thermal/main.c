#include "zarc/control.h"

#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>

int main(void)
{
    const int32_t temperatures[] = {20000, 35000, 45000, 35000, 25000};
    const uint16_t expected[] = {0, 0, 1000, 1000, 0};
    zarc_thermal state;
    if (!zarc_thermal_init(&state, (zarc_thermal_config){25000, 40000, 20})) {
        return EXIT_FAILURE;
    }
    for (size_t i = 0; i < sizeof temperatures / sizeof temperatures[0]; ++i) {
        const uint64_t now = (uint64_t)i * 10u;
        const zarc_temperature sample = {
            (uint64_t)i, now, temperatures[i], ZARC_QUALITY_VALID
        };
        const zarc_thermal_result result = zarc_thermal_step(&state, &sample, now);
        printf("t=%" PRIu64 " ms temperature=%" PRId32
               " mC simulated demand=%u permille fault=%d\n",
               now, sample.temperature_mc, (unsigned)result.simulated_demand_permille,
               (int)result.fault);
        if (result.fault != ZARC_FAULT_NONE ||
            result.simulated_demand_permille != expected[i]) {
            return EXIT_FAILURE;
        }
    }
    return EXIT_SUCCESS;
}
