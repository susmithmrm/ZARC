// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
/* Test-only observations of the C compiler's view; not an exported core API. */
#include "zarc/observation_codec.h"
#include <limits.h>
#include <stddef.h>

void zarc_fixture_codec_abi(size_t out[9])
{
    out[0] = CHAR_BIT;
    out[1] = sizeof(int32_t);
    out[2] = sizeof(zarc_quality);
    out[3] = _Alignof(zarc_quality);
    out[4] = sizeof(zarc_temperature_value);
    out[5] = _Alignof(zarc_temperature_value);
    out[6] = offsetof(zarc_temperature_value, temperature_mc);
    out[7] = offsetof(zarc_temperature_value, quality);
    out[8] = sizeof(bool);
}
