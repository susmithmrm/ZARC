#include "zarc/control.h"

#include <stddef.h>

#define TEMPERATURE_MIN_MC (-40000)
#define TEMPERATURE_MAX_MC 125000

static bool temperature_in_range(int32_t value)
{
    return value >= TEMPERATURE_MIN_MC && value <= TEMPERATURE_MAX_MC;
}

static zarc_thermal_result failure(zarc_thermal *state, zarc_fault reason)
{
    if (state != NULL) {
        state->fault = reason;
        state->fan_on = true;
    }
    return (zarc_thermal_result){1000u, reason};
}

bool zarc_thermal_init(zarc_thermal *state, zarc_thermal_config config)
{
    if (state == NULL) {
        return false;
    }
    *state = (zarc_thermal){0};
    state->fan_on = true;
    state->fault = ZARC_FAULT_CONFIGURATION;
    if (!temperature_in_range(config.off_mc) ||
        !temperature_in_range(config.on_mc) ||
        config.off_mc >= config.on_mc || config.maximum_age_ms == 0u) {
        return false;
    }
    state->config = config;
    state->initialized = true;
    state->fault = ZARC_FAULT_NONE;
    return true;
}

zarc_thermal_result zarc_thermal_step(zarc_thermal *state,
                                      const zarc_temperature *sample,
                                      uint64_t now_ms)
{
    if (state == NULL || !state->initialized) {
        return failure(state, ZARC_FAULT_CONFIGURATION);
    }
    if (state->fault != ZARC_FAULT_NONE) {
        return failure(state, state->fault);
    }
    if (state->observed && now_ms < state->last_now_ms) {
        return failure(state, ZARC_FAULT_CLOCK);
    }
    if (sample == NULL) {
        return failure(state, ZARC_FAULT_MISSING);
    }
    if (sample->quality != ZARC_QUALITY_VALID) {
        return failure(state, ZARC_FAULT_QUALITY);
    }
    if (!temperature_in_range(sample->temperature_mc)) {
        return failure(state, ZARC_FAULT_RANGE);
    }
    if (sample->measured_ms > now_ms) {
        return failure(state, ZARC_FAULT_FUTURE);
    }
    if (now_ms - sample->measured_ms > state->config.maximum_age_ms) {
        return failure(state, ZARC_FAULT_STALE);
    }
    if (state->observed && sample->sequence <= state->last_sequence) {
        return failure(state, ZARC_FAULT_SEQUENCE);
    }
    if (state->observed && sample->measured_ms < state->last_measured_ms) {
        return failure(state, ZARC_FAULT_SAMPLE_TIME);
    }
    if (sample->temperature_mc >= state->config.on_mc) {
        state->fan_on = true;
    } else if (sample->temperature_mc <= state->config.off_mc) {
        state->fan_on = false;
    }
    state->last_now_ms = now_ms;
    state->last_measured_ms = sample->measured_ms;
    state->last_sequence = sample->sequence;
    state->observed = true;
    return (zarc_thermal_result){state->fan_on ? 1000u : 0u, ZARC_FAULT_NONE};
}
