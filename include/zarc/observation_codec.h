// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
#ifndef ZARC_OBSERVATION_CODEC_H
#define ZARC_OBSERVATION_CODEC_H
#include "zarc/control.h"
#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

/* Flat, fixed-size local observation profile. No nested data or allocation. */
enum { ZARC_TEMPERATURE_WIRE_BYTES = 5 };
typedef struct {
    int32_t temperature_mc;
    zarc_quality quality;
} zarc_temperature_value;

/* On refusal, output remains unchanged. Input/output storage must be valid
 * for the given length and must not overlap. This is not a bus standard. */
bool zarc_temperature_encode(zarc_temperature_value value, uint8_t *out, size_t length);
bool zarc_temperature_decode(const uint8_t *raw, size_t length, zarc_temperature_value *out);

#ifdef __cplusplus
}
#endif
#endif
