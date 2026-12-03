// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
#include "zarc/observation_codec.h"

static bool valid(zarc_temperature_value value)
{
    return value.temperature_mc >= -40000 && value.temperature_mc <= 125000 &&
        (value.quality == ZARC_QUALITY_INVALID || value.quality == ZARC_QUALITY_VALID);
}

bool zarc_temperature_encode(zarc_temperature_value value, uint8_t *out, size_t length)
{
    if (out == NULL || length != ZARC_TEMPERATURE_WIRE_BYTES || !valid(value)) {
        return false;
    }
    const uint32_t bits = (uint32_t)value.temperature_mc;
    for (unsigned i = 0; i < 4u; ++i) {
        out[i] = (uint8_t)(bits >> (8u * i));
    }
    out[4] = (uint8_t)value.quality;
    return true;
}

bool zarc_temperature_decode(const uint8_t *raw, size_t length, zarc_temperature_value *out)
{
    if (raw == NULL || out == NULL || length != ZARC_TEMPERATURE_WIRE_BYTES ||
        raw[4] > 1u) {
        return false;
    }
    uint32_t bits = 0u;
    for (unsigned i = 0; i < 4u; ++i) {
        bits |= (uint32_t)raw[i] << (8u * i);
    }
    const int64_t signed_value = bits <= INT32_MAX ? (int64_t)bits :
        (int64_t)bits - INT64_C(4294967296);
    if (signed_value < -40000 || signed_value > 125000) {
        return false;
    }
    const zarc_temperature_value decoded = {(int32_t)signed_value, (zarc_quality)raw[4]};
    *out = decoded;
    return true;
}
