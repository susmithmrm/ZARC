#include "zarc/control.h"

#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>

#define CHECK(condition) do { \
    if (!(condition)) { \
        fprintf(stderr, "line %d: %s\n", __LINE__, #condition); \
        return EXIT_FAILURE; \
    } \
} while (0)

static const zarc_thermal_config config = {25000, 40000, 20};

static zarc_temperature sample(uint64_t seq, uint64_t time, int32_t value)
{
    return (zarc_temperature){seq, time, value, ZARC_QUALITY_VALID};
}

int main(void)
{
    zarc_thermal s = {0};
    zarc_temperature x = sample(0, 100, 25000);
    CHECK(zarc_thermal_step(&s, &x, 100).fault == ZARC_FAULT_CONFIGURATION);
    CHECK(zarc_thermal_step(NULL, &x, 100).fault == ZARC_FAULT_CONFIGURATION);
    CHECK(!zarc_thermal_init(NULL, config));
    CHECK(!zarc_thermal_init(&s, (zarc_thermal_config){40000, 25000, 20}));
    CHECK(!zarc_thermal_init(&s, (zarc_thermal_config){25000, 40000, 0}));
    CHECK(!zarc_thermal_init(&s, (zarc_thermal_config){-40001, 40000, 20}));
    CHECK(zarc_thermal_init(&s, config));
    CHECK(zarc_thermal_step(&s, &x, 120).simulated_demand_permille == 0);
    x = sample(1, 120, 40000);
    CHECK(zarc_thermal_step(&s, &x, 120).simulated_demand_permille == 1000);
    x = sample(2, 121, 30000);
    CHECK(zarc_thermal_step(&s, &x, 121).simulated_demand_permille == 1000);
    x = sample(3, 122, 25000);
    CHECK(zarc_thermal_step(&s, &x, 122).simulated_demand_permille == 0);
    CHECK(zarc_thermal_step(&s, &x, 123).fault == ZARC_FAULT_SEQUENCE);
    x = sample(4, 124, 20000);
    zarc_thermal_result r = zarc_thermal_step(&s, &x, 124);
    CHECK(r.fault == ZARC_FAULT_SEQUENCE && r.simulated_demand_permille == 1000);

    CHECK(zarc_thermal_init(&s, config));
    CHECK(zarc_thermal_step(&s, NULL, 0).fault == ZARC_FAULT_MISSING);
    CHECK(zarc_thermal_init(&s, config));
    x = sample(0, 101, 20000);
    CHECK(zarc_thermal_step(&s, &x, 100).fault == ZARC_FAULT_FUTURE);
    CHECK(zarc_thermal_init(&s, config));
    x = sample(0, 100, 20000);
    CHECK(zarc_thermal_step(&s, &x, 121).fault == ZARC_FAULT_STALE);
    CHECK(zarc_thermal_init(&s, config));
    x.quality = ZARC_QUALITY_INVALID;
    CHECK(zarc_thermal_step(&s, &x, 100).fault == ZARC_FAULT_QUALITY);
    CHECK(zarc_thermal_init(&s, config));
    x = sample(0, 100, 125001);
    CHECK(zarc_thermal_step(&s, &x, 100).fault == ZARC_FAULT_RANGE);
    CHECK(zarc_thermal_init(&s, config));
    x = sample(0, 100, 20000);
    CHECK(zarc_thermal_step(&s, &x, 110).fault == ZARC_FAULT_NONE);
    x = sample(1, 100, 20000);
    CHECK(zarc_thermal_step(&s, &x, 109).fault == ZARC_FAULT_CLOCK);
    CHECK(zarc_thermal_init(&s, config));
    x = sample(0, 100, 20000);
    CHECK(zarc_thermal_step(&s, &x, 110).fault == ZARC_FAULT_NONE);
    x = sample(1, 99, 20000);
    CHECK(zarc_thermal_step(&s, &x, 110).fault == ZARC_FAULT_SAMPLE_TIME);
    CHECK(zarc_thermal_init(&s, config));
    x = sample(UINT64_MAX, UINT64_MAX - 20u, -40000);
    CHECK(zarc_thermal_step(&s, &x, UINT64_MAX).fault == ZARC_FAULT_NONE);
    x = sample(0, UINT64_MAX, 125000);
    CHECK(zarc_thermal_step(&s, &x, UINT64_MAX).fault == ZARC_FAULT_SEQUENCE);
    return EXIT_SUCCESS;
}
