#ifndef ZARC_REFERENCE_SCENARIO_H
#define ZARC_REFERENCE_SCENARIO_H

/* Shared logical inputs only; no scheduler, provider or physical plant. */
#include "zarc/control.h"
#include <stddef.h>

enum { ZARC_REFERENCE_STEPS = 5, ZARC_REFERENCE_SCENARIOS = 4 };
typedef enum {
    ZARC_REFERENCE_NOMINAL = 0, ZARC_REFERENCE_STALE,
    ZARC_REFERENCE_INVALID, ZARC_REFERENCE_DUPLICATE
} zarc_reference_scenario;

static inline const char *zarc_reference_name(zarc_reference_scenario scenario)
{
    static const char *const names[] = {"nominal", "stale", "invalid", "duplicate"};
    return names[(unsigned)scenario];
}

static inline zarc_temperature zarc_reference_input(zarc_reference_scenario scenario,
                                                   size_t index)
{
    const int32_t temps[] = {20000, 35000, 45000, 35000, 25000};
    const uint64_t now = (uint64_t)index * 10u;
    zarc_temperature sample = {(uint64_t)index, now, temps[index], ZARC_QUALITY_VALID};
    if (index == 3u && scenario == ZARC_REFERENCE_STALE) sample.measured_ms = 9u;
    if (index == 3u && scenario == ZARC_REFERENCE_INVALID) sample.quality = ZARC_QUALITY_INVALID;
    if (index == 3u && scenario == ZARC_REFERENCE_DUPLICATE) sample.sequence = 2u;
    return sample;
}
#endif
