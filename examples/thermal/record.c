#ifdef ZARC_PACED_REFERENCE
#define _POSIX_C_SOURCE 200809L
#include <time.h>
#include <errno.h>
#endif
/* Benign logical-time experiment. No physical I/O or vehicle commands. */
#include "zarc/control.h"
#include "reference_scenario.h"
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(int argc, char **argv)
{
    if (argc != 2) return EXIT_FAILURE;
    unsigned s = 0;
    for (; s < ZARC_REFERENCE_SCENARIOS; ++s) {
        if (strcmp(argv[1],zarc_reference_name((zarc_reference_scenario)s)) == 0) break;
    }
    if (s == ZARC_REFERENCE_SCENARIOS) return EXIT_FAILURE;
    zarc_reference_scenario scenario = (zarc_reference_scenario)s;
    zarc_thermal state;
    if (!zarc_thermal_init(&state, (zarc_thermal_config){25000, 40000, 20})) {
        return EXIT_FAILURE;
    }
    for (size_t i = 0; i < ZARC_REFERENCE_STEPS; ++i) {
        const uint64_t now = (uint64_t)i * 10u;
        const zarc_temperature sample = zarc_reference_input(scenario,i);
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
#ifdef ZARC_PACED_REFERENCE
        if (fflush(stdout) != 0) return EXIT_FAILURE;
        struct timespec delay = {0, 200000000L};
        while (nanosleep(&delay, &delay) != 0) {
            if (errno != EINTR) return EXIT_FAILURE;
        }
#endif
    }
    return fflush(stdout) == 0 ? EXIT_SUCCESS : EXIT_FAILURE;
}
