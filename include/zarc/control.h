#ifndef ZARC_CONTROL_H
#define ZARC_CONTROL_H

#include <stdbool.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/* All timestamps use one monotonic millisecond clock within a session. */
typedef enum {
    ZARC_QUALITY_INVALID = 0,
    ZARC_QUALITY_VALID = 1
} zarc_quality;

typedef struct {
    uint64_t sequence;
    uint64_t measured_ms;
    int32_t temperature_mc;
    zarc_quality quality;
} zarc_temperature;

typedef struct {
    int32_t off_mc;
    int32_t on_mc;
    uint64_t maximum_age_ms;
} zarc_thermal_config;

typedef enum {
    ZARC_FAULT_NONE = 0,
    ZARC_FAULT_CONFIGURATION,
    ZARC_FAULT_MISSING,
    ZARC_FAULT_QUALITY,
    ZARC_FAULT_RANGE,
    ZARC_FAULT_CLOCK,
    ZARC_FAULT_FUTURE,
    ZARC_FAULT_STALE,
    ZARC_FAULT_SEQUENCE,
    ZARC_FAULT_SAMPLE_TIME
} zarc_fault;

typedef struct {
    uint16_t simulated_demand_permille;
    zarc_fault fault;
} zarc_thermal_result;

/* Single-owner state. No concurrent access or persistence is provided. */
typedef struct {
    zarc_thermal_config config;
    uint64_t last_now_ms;
    uint64_t last_measured_ms;
    uint64_t last_sequence;
    zarc_fault fault;
    bool initialized;
    bool observed;
    bool fan_on;
} zarc_thermal;

bool zarc_thermal_init(zarc_thermal *state, zarc_thermal_config config);

/* Each invocation consumes one new sample. A fault latches until reinitialization.
 * Demand is an experiment value, not a physical output or safety decision. */
zarc_thermal_result zarc_thermal_step(zarc_thermal *state,
                                      const zarc_temperature *sample,
                                      uint64_t now_ms);

#ifdef __cplusplus
}
#endif
#endif
