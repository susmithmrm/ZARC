/* Zephyr native_sim reference fixture; same portable control and inputs as host. */
#include <zephyr/kernel.h>
#include <zephyr/sys/printk.h>
#include <zephyr/ztest.h>
#include "reference_scenario.h"
#include "zarc/observation_codec.h"

ZTEST(zarc_reference, test_replay)
{
    for (unsigned s = 0; s < ZARC_REFERENCE_SCENARIOS; ++s) {
        zarc_reference_scenario scenario = (zarc_reference_scenario)s;
        zarc_thermal state;
        zassert_true(zarc_thermal_init(&state, (zarc_thermal_config){25000,40000,20}));
        for (size_t i = 0; i < ZARC_REFERENCE_STEPS; ++i) {
            uint64_t now = (uint64_t)i * 10u;
            zarc_temperature sample = zarc_reference_input(scenario,i);
            uint8_t wire[ZARC_TEMPERATURE_WIRE_BYTES];
            zarc_temperature_value decoded;
            zassert_true(zarc_temperature_encode((zarc_temperature_value){sample.temperature_mc,sample.quality},wire,sizeof wire));
            zassert_true(zarc_temperature_decode(wire,sizeof wire,&decoded));
            zassert_equal(decoded.temperature_mc,sample.temperature_mc);
            zassert_equal(decoded.quality,sample.quality);
            sample.temperature_mc=decoded.temperature_mc;
            sample.quality=decoded.quality;
            zarc_thermal_result result = zarc_thermal_step(&state,&sample,now);
            /* All fixture metadata fits unsigned int. Kernel scheduling is not measured. */
            printk("ZARC_FRAME %s {\"generation\":%u,\"now_ms\":%u,"
                   "\"sequence\":%u,\"measured_ms\":%u,\"temperature_mc\":%d,"
                   "\"input_quality\":%d,\"simulated_demand_permille\":%u,\"fault\":%d}\n",
                   zarc_reference_name(scenario), (unsigned)i, (unsigned)now,
                   (unsigned)sample.sequence, (unsigned)sample.measured_ms,
                   (int)sample.temperature_mc, (int)sample.quality,
                   (unsigned)result.simulated_demand_permille, (int)result.fault);
            k_sleep(K_MSEC(10));
        }
    }
    printk("ZARC_REPLAY_COMPLETE\n");
}

ZTEST_SUITE(zarc_reference, NULL, NULL, NULL, NULL, NULL);
