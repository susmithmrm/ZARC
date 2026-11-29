/* SPDX-License-Identifier: MIT */
#include "sample_contract.h"

/* Alternate laboratory implementation, same author and contract. */
struct wp01_sample wp01_source(uint16_t input)
{
    uint32_t next = (uint32_t)input + UINT32_C(1);
    return (struct wp01_sample){
        .value = (uint16_t)(next > UINT16_MAX ? UINT16_MAX : next),
        .valid = true
    };
}
