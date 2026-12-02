/* Benign logical-time experiment. No physical I/O or vehicle commands. */
#include "zarc/control.h"
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(int argc, char **argv)
{
    if (argc != 2 || (strcmp(argv[1], "nominal") != 0 &&
                      strcmp(argv[1], "stale") != 0 &&
                      strcmp(argv[1], "invalid") != 0 &&
                      strcmp(argv[1], "duplicate") != 0)) {
        return EXIT_FAILURE;
    }
    const int32_t temps[] = {20000, 35000, 45000, 35000, 25000};
    zarc_thermal state;
    if (!zarc_thermal_init(&state, (zarc_thermal_config){25000, 40000, 20})) {
        return EXIT_FAILURE;
    }
    for (size_t i = 0; i < sizeof temps / sizeof temps[0]; ++i) {
        const uint64_t now = (uint64_t)i * 10u;
        zarc_temperature sample = {(uint64_t)i, now, temps[i], ZARC_QUALITY_VALID};
        if (i == 3u && strcmp(argv[1], "stale") == 0) {
            sample.measured_ms = 9u;
        }
        if (i == 3u && strcmp(argv[1], "invalid") == 0) {
            sample.quality = ZARC_QUALITY_INVALID;
        }
        if (i == 3u && strcmp(argv[1], "duplicate") == 0) {
            sample.sequence = 2u;
        }
        const zarc_thermal_result result = zarc_thermal_step(&state, &sample, now);
        if (printf("{\"generation\":%zu,\"now_ms\":%" PRIu64
                   ",\"sequence\":%" PRIu64 ",\"measured_ms\":%" PRIu64
                   ",\"temperature_mc\":%" PRId32 ",\"input_quality\":%d"
                   ",\"simulated_demand_permille\":%u,\"fault\":%d}\n",
                   i, now, sample.sequence, sample.measured_ms,
                   sample.temperature_mc, (int)sample.quality,
                   (unsigned)result.simulated_demand_permille, (int)result.fault) < 0) {
            return EXIT_FAILURE;
        }
    }
    return fflush(stdout) == 0 ? EXIT_SUCCESS : EXIT_FAILURE;
}
