/* SPDX-License-Identifier: MIT */
#include "sample_contract.h"

struct wp01_sample wp01_source(uint16_t input)
{
    uint16_t result = input;
    if (result < UINT16_MAX) {
        ++result;
    }
    return (struct wp01_sample){.value = result, .valid = true};
}
