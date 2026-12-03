/* SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors */
/* SPDX-License-Identifier: MIT */
/* Benchmark adapter: use plain Zephyr Ztest with the unchanged shared subject. */
#include <zephyr/kernel.h>
#include <zephyr/sys/printk.h>
#include <zephyr/ztest.h>
#include "zarc/control.h"

static const int32_t on_threshold = 40000;

ZTEST(wp01_upstream, test_same_workload)
{
    static const char *const names[] = {"nominal", "stale", "invalid", "duplicate"};
    static const int32_t temperatures[] = {20000, 35000, 45000, 35000, 25000};
    for (unsigned scenario = 0; scenario < 4; ++scenario) {
        zarc_thermal state;
        zassert_true(zarc_thermal_init(&state, (zarc_thermal_config){25000, on_threshold, 20}));
        for (unsigned i = 0; i < 5; ++i) {
            unsigned now = i * 10u;
            zarc_temperature sample = {i, now, temperatures[i], ZARC_QUALITY_VALID};
            if (i == 3 && scenario == 1) {
                sample.measured_ms = 9;
            } else if (i == 3 && scenario == 2) {
                sample.quality = ZARC_QUALITY_INVALID;
            } else if (i == 3 && scenario == 3) {
                sample.sequence = 2;
            }
            zarc_thermal_result result = zarc_thermal_step(&state, &sample, now);
            zarc_fault fault = ZARC_FAULT_NONE;
            if (i >= 3) {
                static const zarc_fault late[] = {
                    ZARC_FAULT_NONE, ZARC_FAULT_STALE, ZARC_FAULT_QUALITY, ZARC_FAULT_SEQUENCE
                };
                fault = late[scenario];
            }
            unsigned demand = (fault != ZARC_FAULT_NONE ||
                               (on_threshold == 40000 && (i == 2 || i == 3))) ? 1000 : 0;
            zassert_equal(result.fault, fault);
            zassert_equal(result.simulated_demand_permille, demand);
            printk("UPSTREAM_FRAME %s {\"generation\":%u,\"now_ms\":%u,"
                   "\"sequence\":%u,\"measured_ms\":%u,\"temperature_mc\":%d,"
                   "\"input_quality\":%d,\"simulated_demand_permille\":%u,\"fault\":%d}\n",
                   names[scenario], i, now, (unsigned)sample.sequence, (unsigned)sample.measured_ms,
                   (int)sample.temperature_mc, (int)sample.quality,
                   (unsigned)result.simulated_demand_permille, (int)result.fault);
            k_sleep(K_MSEC(10));
        }
    }
    printk("UPSTREAM_REPLAY_COMPLETE\n");
}

ZTEST_SUITE(wp01_upstream, NULL, NULL, NULL, NULL, NULL);
