// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
#include <zephyr/kernel.h>
#include <zephyr/sys/printk.h>
#include <zephyr/ztest.h>
#include "seeded_scenario.h"

ZTEST(zarc_seeded, test_seeded)
{
    const uint32_t seeds[] = {0u, 1u, UINT32_MAX};
    for (size_t j=0; j<sizeof(seeds)/sizeof(seeds[0]); ++j) {
        for (unsigned s=0; s<ZARC_REFERENCE_SCENARIOS; ++s) {
            const zarc_reference_scenario scenario=(zarc_reference_scenario)s;
            uint32_t rng=seeds[j];
            zarc_thermal state;
            zassert_true(zarc_thermal_init(&state,(zarc_thermal_config){25000,40000,20}));
            for (size_t i=0; i<ZARC_REFERENCE_STEPS; ++i) {
                zarc_temperature sample=zarc_seeded_input(scenario,i,&rng);
                uint64_t now=(uint64_t)i*10u;
                zarc_thermal_result result=zarc_thermal_step(&state,&sample,now);
                printk("ZARC_SEEDED %u %s {\"generation\":%u,\"now_ms\":%u,"
                       "\"sequence\":%u,\"measured_ms\":%u,\"temperature_mc\":%d,"
                       "\"input_quality\":%d,\"simulated_demand_permille\":%u,\"fault\":%d}\n",
                       (unsigned)seeds[j],zarc_reference_name(scenario),(unsigned)i,(unsigned)now,
                       (unsigned)sample.sequence,(unsigned)sample.measured_ms,(int)sample.temperature_mc,
                       (int)sample.quality,(unsigned)result.simulated_demand_permille,(int)result.fault);
                k_sleep(K_MSEC(10));
            }
        }
    }
    printk("ZARC_SEEDED_COMPLETE\n");
}
ZTEST_SUITE(zarc_seeded,NULL,NULL,NULL,NULL,NULL);
