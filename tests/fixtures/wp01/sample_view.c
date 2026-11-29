/* SPDX-License-Identifier: MIT */
#include "sample_contract.h"
#include <stddef.h>

bool wp01_view(struct wp01_sample sample, uint16_t *out)
{
    if (!sample.valid || out == NULL) {
        return false;
    }
    *out = sample.value;
    return true;
}
