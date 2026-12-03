// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
#include "zarc/observation_codec.h"
#include <array>
#include <climits>
#include <cstddef>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <type_traits>

extern "C" void zarc_fixture_codec_abi(std::size_t out[9]);

namespace {
static_assert(std::is_standard_layout_v<zarc_temperature_value>);
static_assert(std::is_trivially_copyable_v<zarc_temperature_value>);
static_assert(CHAR_BIT == 8 && sizeof(std::int32_t) == 4);
static_assert(ZARC_TEMPERATURE_WIRE_BYTES == 5);

using Wire = std::array<std::uint8_t, ZARC_TEMPERATURE_WIRE_BYTES>;

bool check_layout()
{
    std::array<std::size_t, 9> actual{};
    zarc_fixture_codec_abi(actual.data());
    const std::array<std::size_t, 9> expected{{
        CHAR_BIT, sizeof(std::int32_t), sizeof(zarc_quality), alignof(zarc_quality),
        sizeof(zarc_temperature_value), alignof(zarc_temperature_value),
        offsetof(zarc_temperature_value, temperature_mc), offsetof(zarc_temperature_value, quality), sizeof(bool)
    }};
    if (actual != expected) {
        return false;
    }
    std::cout << "octet_bits=" << actual[0] << " int32_size=" << actual[1]
              << " quality_size=" << actual[2] << " quality_align=" << actual[3]
              << " value_size=" << actual[4] << " value_align=" << actual[5]
              << " temperature_offset=" << actual[6] << " quality_offset=" << actual[7]
              << " bool_size=" << actual[8] << '\n';
    return true;
}

bool check_vector(const zarc_temperature_value value, const Wire &expected)
{
    std::array<std::uint8_t, 7> caller{{0xaa, 0, 0, 0, 0, 0, 0xbb}};
    if (!zarc_temperature_encode(value, caller.data() + 1, expected.size())
        || caller.front() != 0xaa || caller.back() != 0xbb) {
        return false;
    }
    for (std::size_t i = 0; i < expected.size(); ++i) {
        if (caller[i + 1] != expected[i]) {
            return false;
        }
    }
    auto caller_input = expected;
    zarc_temperature_value result{0, ZARC_QUALITY_INVALID};
    if (!zarc_temperature_decode(caller_input.data(), caller_input.size(), &result) || caller_input != expected) {
        return false;
    }
    caller_input[0] ^= 0xff; // Subsequent caller-buffer reuse cannot change the decoded value.
    return result.temperature_mc == value.temperature_mc && result.quality == value.quality;
}

bool check_refusals()
{
    const Wire wire{{2, 1, 0, 0, 2}};
    const Wire good{{2, 1, 0, 0, 1}};
    zarc_temperature_value value{4321, ZARC_QUALITY_VALID};
    Wire output{{5, 4, 3, 2, 1}};
    const auto original = output;
    return !zarc_temperature_decode(wire.data(), wire.size(), &value)
        && !zarc_temperature_decode(good.data(), good.size() - 1, &value)
        && value.temperature_mc == 4321 && value.quality == ZARC_QUALITY_VALID
        && !zarc_temperature_encode(value, output.data(), output.size() - 1)
        && !zarc_temperature_encode({125001, ZARC_QUALITY_VALID}, output.data(), output.size())
        && output == original;
}
}

int main()
{
    if (!check_layout()
        || !check_vector({-258, ZARC_QUALITY_INVALID}, Wire{{0xfe, 0xfe, 0xff, 0xff, 0}})
        || !check_vector({125000, ZARC_QUALITY_VALID}, Wire{{0x48, 0xe8, 0x01, 0, 1}})
        || !check_refusals()) {
        std::cerr << "C++ codec supplier fixture mismatch\n";
        return EXIT_FAILURE;
    }
    std::cout << "PASS: C/C++ layout, fixed wire vectors, refusal and caller-owned storage\n";
    return EXIT_SUCCESS;
}
