// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
#include "zarc/observation_codec.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define CHECK(condition) do { \
    if (!(condition)) { fprintf(stderr, "line %d: %s\n", __LINE__, #condition); return EXIT_FAILURE; } \
} while (0)

int main(void)
{
    uint8_t wire[ZARC_TEMPERATURE_WIRE_BYTES + 1] = {0,0,0,0,0,0xa5};
    const uint8_t negative[] = {255,255,255,255,1};
    const uint8_t positive[] = {0xa8,0x61,0,0,0};
    zarc_temperature_value decoded = {123,ZARC_QUALITY_INVALID};
    CHECK(zarc_temperature_encode((zarc_temperature_value){-1,ZARC_QUALITY_VALID},wire,5));
    CHECK(memcmp(wire,negative,5)==0 && wire[5]==0xa5);
    CHECK(zarc_temperature_encode((zarc_temperature_value){25000,ZARC_QUALITY_INVALID},wire,5));
    CHECK(memcmp(wire,positive,5)==0 && wire[5]==0xa5);
    for (int32_t t=-40000; t<=125000; ++t) {
        for (unsigned q=0; q<=1; ++q) {
            CHECK(zarc_temperature_encode((zarc_temperature_value){t,(zarc_quality)q},wire,5));
            CHECK(zarc_temperature_decode(wire,5,&decoded));
            CHECK(decoded.temperature_mc==t && decoded.quality==(zarc_quality)q && wire[5]==0xa5);
        }
    }
    uint8_t before[sizeof wire];
    memcpy(before,wire,sizeof wire);
    CHECK(!zarc_temperature_encode((zarc_temperature_value){125001,ZARC_QUALITY_VALID},wire,5));
    CHECK(!zarc_temperature_encode((zarc_temperature_value){-40001,ZARC_QUALITY_VALID},wire,5));
    CHECK(!zarc_temperature_encode((zarc_temperature_value){0,(zarc_quality)2},wire,5));
    CHECK(!zarc_temperature_encode((zarc_temperature_value){0,ZARC_QUALITY_VALID},wire,4));
    CHECK(!zarc_temperature_encode((zarc_temperature_value){0,ZARC_QUALITY_VALID},wire,6));
    CHECK(!zarc_temperature_encode((zarc_temperature_value){0,ZARC_QUALITY_VALID},NULL,5));
    CHECK(memcmp(before,wire,sizeof wire)==0);
    decoded=(zarc_temperature_value){123,ZARC_QUALITY_INVALID};
    CHECK(!zarc_temperature_decode(wire,4,&decoded));
    CHECK(!zarc_temperature_decode(wire,6,&decoded));
    CHECK(!zarc_temperature_decode(NULL,5,&decoded));
    CHECK(!zarc_temperature_decode(wire,5,NULL));
    wire[4]=2;
    CHECK(!zarc_temperature_decode(wire,5,&decoded));
    const uint8_t upper[] = {0xff,0xff,0xff,0x7f,1};
    const uint8_t lower[] = {0,0,0,0x80,1};
    CHECK(!zarc_temperature_decode(upper,5,&decoded));
    CHECK(!zarc_temperature_decode(lower,5,&decoded));
    CHECK(decoded.temperature_mc==123 && decoded.quality==ZARC_QUALITY_INVALID);
    return EXIT_SUCCESS;
}
