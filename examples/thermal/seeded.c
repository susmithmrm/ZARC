// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
/* Host-only synthetic input generator, shared controller unchanged. */
#include "zarc/control.h"
#include "reference_scenario.h"
#include <errno.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static uint32_t next(uint32_t *state) {
    *state = *state * UINT32_C(1664525) + UINT32_C(1013904223);
    return *state;
}
int main(int argc,char **argv) {
    if(argc!=3 || !argv[1][0] || strspn(argv[1],"0123456789")!=strlen(argv[1])) return EXIT_FAILURE;
    char *end=NULL;
    errno=0;
    unsigned long long parsed=strtoull(argv[1],&end,10);
    if(errno || *end || parsed>UINT32_MAX) return EXIT_FAILURE;
    uint32_t rng=(uint32_t)parsed;
    unsigned s=0;
    for(;s<ZARC_REFERENCE_SCENARIOS;++s)
        if(strcmp(argv[2],zarc_reference_name((zarc_reference_scenario)s))==0)break;
    if(s==ZARC_REFERENCE_SCENARIOS)return EXIT_FAILURE;
    zarc_thermal state;
    if(!zarc_thermal_init(&state,(zarc_thermal_config){25000,40000,20}))return EXIT_FAILURE;
    for(size_t i=0;i<ZARC_REFERENCE_STEPS;++i) {
        zarc_temperature sample=zarc_reference_input((zarc_reference_scenario)s,i);
        /* Preserve the fixed fixture's threshold classifications, including final off. */
        const int32_t offset=(int32_t)(next(&rng)%2001u)-1000;
        sample.temperature_mc += i==4u ? offset-1000 : offset;
        const uint64_t now=(uint64_t)i*10u;
        zarc_thermal_result result=zarc_thermal_step(&state,&sample,now);
        if(printf("{\"generation\":%zu,\"now_ms\":%" PRIu64
            ",\"sequence\":%" PRIu64 ",\"measured_ms\":%" PRIu64
            ",\"temperature_mc\":%" PRId32 ",\"input_quality\":%d"
            ",\"simulated_demand_permille\":%u,\"fault\":%d}\n",
            i,now,sample.sequence,sample.measured_ms,sample.temperature_mc,(int)sample.quality,
            (unsigned)result.simulated_demand_permille,(int)result.fault)<0)return EXIT_FAILURE;
    }
    return fflush(stdout)==0?EXIT_SUCCESS:EXIT_FAILURE;
}
