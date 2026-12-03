/* SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors */
/* SPDX-License-Identifier: MIT */
#include "reference_scenario.h"
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>

#ifndef ZARC_TRACE_COST_ENABLED
#error "compile with an explicit ZARC_TRACE_COST_ENABLED=0 or =1"
#endif
#if ZARC_TRACE_COST_ENABLED != 0 && ZARC_TRACE_COST_ENABLED != 1
#error "trace switch must be Boolean"
#endif

enum { RECORDS_PER_LOOP = ZARC_REFERENCE_SCENARIOS * ZARC_REFERENCE_STEPS };
enum { LOOPS = 1000 };

int main(void)
{
#if ZARC_TRACE_COST_ENABLED
    static char trace_buffer[4096];
    if (setvbuf(stderr, trace_buffer, _IOFBF, sizeof(trace_buffer)) != 0) return EXIT_FAILURE;
#endif
    uint64_t oracle = UINT64_C(14695981039346656037);
    for (unsigned repeat = 0; repeat < LOOPS; ++repeat) {
        for (unsigned s = 0; s < ZARC_REFERENCE_SCENARIOS; ++s) {
            zarc_thermal state;
            if (!zarc_thermal_init(&state, (zarc_thermal_config){25000, 40000, 20})) {
                return EXIT_FAILURE;
            }
            for (size_t i = 0; i < ZARC_REFERENCE_STEPS; ++i) {
                const zarc_temperature sample = zarc_reference_input((zarc_reference_scenario)s, i);
                const zarc_thermal_result result = zarc_thermal_step(&state, &sample, (uint64_t)i * 10u);
                const unsigned char record[] = {(unsigned char)s, (unsigned char)i,
                    (unsigned char)(result.simulated_demand_permille & 0xFFu),
                    (unsigned char)(result.simulated_demand_permille >> 8u), (unsigned char)result.fault};
                for (size_t j = 0; j < sizeof(record); ++j) {
                    oracle = (oracle ^ record[j]) * UINT64_C(1099511628211);
                }
#if ZARC_TRACE_COST_ENABLED
                if (fwrite(record, sizeof(record), 1, stderr) != 1) return EXIT_FAILURE;
#endif
            }
        }
    }
#if ZARC_TRACE_COST_ENABLED
    if (fflush(stderr) != 0) return EXIT_FAILURE;
#endif
    if (printf("%u %016" PRIx64 "\n", (unsigned)(LOOPS * RECORDS_PER_LOOP), oracle) < 0) return EXIT_FAILURE;
    return fflush(stdout) == 0 ? EXIT_SUCCESS : EXIT_FAILURE;
}
