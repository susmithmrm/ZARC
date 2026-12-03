// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
#include "zarc/observation_codec.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define CHECK(condition) do { \
    if (!(condition)) { fprintf(stderr, "line %d: %s\n", __LINE__, #condition); return false; } \
} while (0)

static bool compare_vector(int32_t sample, zarc_quality quality, const uint8_t expected[5])
{
    uint8_t bytes[7] = {0x70, 0, 0, 0, 0, 0, 0x71};
    zarc_temperature_value value = {0, ZARC_QUALITY_INVALID};
    CHECK(zarc_temperature_encode((zarc_temperature_value){sample, quality}, bytes + 1, 5));
    CHECK(memcmp(bytes + 1, expected, 5) == 0);
    CHECK(bytes[0] == 0x70 && bytes[6] == 0x71);
    CHECK(zarc_temperature_decode(expected, 5, &value));
    CHECK(value.temperature_mc == sample && value.quality == quality);
    return true;
}

static bool exact_layout(void)
{
    CHECK(ZARC_TEMPERATURE_WIRE_BYTES == 5);
    CHECK(compare_vector(258, ZARC_QUALITY_VALID, (const uint8_t[]){2, 1, 0, 0, 1}));
    CHECK(compare_vector(-258, ZARC_QUALITY_INVALID, (const uint8_t[]){254, 254, 255, 255, 0}));
    return true;
}

static bool exact_length(void)
{
    const uint8_t wire[6] = {2, 1, 0, 0, 1, 0};
    for (size_t length = 0; length <= sizeof wire; ++length) {
        if (length == 5) {
            continue;
        }
        zarc_temperature_value value = {4321, ZARC_QUALITY_VALID};
        uint8_t output[6] = {1, 2, 3, 4, 5, 6};
        const uint8_t untouched[6] = {1, 2, 3, 4, 5, 6};
        CHECK(!zarc_temperature_decode(wire, length, &value));
        CHECK(value.temperature_mc == 4321 && value.quality == ZARC_QUALITY_VALID);
        CHECK(!zarc_temperature_encode((zarc_temperature_value){123, ZARC_QUALITY_VALID}, output, length));
        CHECK(memcmp(output, untouched, sizeof output) == 0);
    }
    return true;
}

static bool quality_codes(void)
{
    CHECK(compare_vector(258, ZARC_QUALITY_INVALID, (const uint8_t[]){2, 1, 0, 0, 0}));
    CHECK(compare_vector(258, ZARC_QUALITY_VALID, (const uint8_t[]){2, 1, 0, 0, 1}));
    for (unsigned byte = 2; byte <= UINT8_MAX; ++byte) {
        const uint8_t wire[5] = {2, 1, 0, 0, (uint8_t)byte};
        zarc_temperature_value value = {4321, ZARC_QUALITY_VALID};
        uint8_t output[5] = {1, 2, 3, 4, 5};
        CHECK(!zarc_temperature_decode(wire, sizeof wire, &value));
        CHECK(value.temperature_mc == 4321 && value.quality == ZARC_QUALITY_VALID);
        CHECK(!zarc_temperature_encode((zarc_temperature_value){258, (zarc_quality)byte}, output, sizeof output));
        CHECK(memcmp(output, (const uint8_t[]){1, 2, 3, 4, 5}, sizeof output) == 0);
    }
    return true;
}

static bool numeric_envelope(void)
{
    CHECK(compare_vector(-40000, ZARC_QUALITY_VALID, (const uint8_t[]){192, 99, 255, 255, 1}));
    CHECK(compare_vector(125000, ZARC_QUALITY_VALID, (const uint8_t[]){72, 232, 1, 0, 1}));
    const uint8_t raw[][5] = {{191, 99, 255, 255, 1}, {73, 232, 1, 0, 1}};
    const int32_t sample[] = {-40001, 125001};
    for (size_t row = 0; row < sizeof sample / sizeof *sample; ++row) {
        zarc_temperature_value value = {4321, ZARC_QUALITY_VALID};
        uint8_t output[5] = {1, 2, 3, 4, 5};
        CHECK(!zarc_temperature_decode(raw[row], sizeof raw[0], &value));
        CHECK(value.temperature_mc == 4321 && value.quality == ZARC_QUALITY_VALID);
        CHECK(!zarc_temperature_encode((zarc_temperature_value){sample[row], ZARC_QUALITY_VALID}, output, sizeof output));
        CHECK(memcmp(output, (const uint8_t[]){1, 2, 3, 4, 5}, sizeof output) == 0);
    }
    return true;
}

int main(int argc, char **argv)
{
    const struct { const char *id; bool (*run)(void); } cases[] = {
        {"OCF-01", exact_layout}, {"OCF-02", exact_length},
        {"OCF-03", quality_codes}, {"OCF-04", numeric_envelope}
    };
    if (argc != 2) {
        return EXIT_FAILURE;
    }
    for (size_t row = 0; row < sizeof cases / sizeof *cases; ++row) {
        if (strcmp(argv[1], "--list") == 0) {
            puts(cases[row].id);
        } else if (strcmp(argv[1], cases[row].id) == 0) {
            if (!cases[row].run()) {
                return EXIT_FAILURE;
            }
            puts(cases[row].id);
            return EXIT_SUCCESS;
        }
    }
    return strcmp(argv[1], "--list") == 0 ? EXIT_SUCCESS : EXIT_FAILURE;
}
