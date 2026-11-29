/* SPDX-License-Identifier: MIT */
#include "sample_contract.h"
#include <assert.h>

int main(void)
{
    struct wp01_sample initial = {0};
    assert(!initial.valid);
    for (uint32_t i = 0; i <= UINT16_MAX; ++i) {
        struct wp01_sample value = wp01_source((uint16_t)i);
        assert(value.valid);
        assert(value.value == (i == UINT16_MAX ? i : i + 1u));
    }
    return 0;
}
