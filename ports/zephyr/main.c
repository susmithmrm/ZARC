#include <zephyr/kernel.h>
#include <zephyr/sys/printk.h>
#include "zarc/control.h"

int main(void)
{
    zarc_thermal state;
    const int32_t values[] = {20000, 45000, 35000, 25000};
    if (!zarc_thermal_init(&state, (zarc_thermal_config){25000, 40000, 20})) {
        return 1;
    }
    for (uint64_t i = 0; i < 4u; ++i) {
        const uint64_t now = (uint64_t)k_uptime_get();
        const zarc_temperature sample = {i, now, values[i], ZARC_QUALITY_VALID};
        const zarc_thermal_result result = zarc_thermal_step(&state, &sample, now);
        printk("simulated demand=%u fault=%d\n",
               (unsigned)result.simulated_demand_permille, (int)result.fault);
        if (result.fault != ZARC_FAULT_NONE) {
            return 1;
        }
        k_sleep(K_MSEC(10));
    }
    return 0;
}
