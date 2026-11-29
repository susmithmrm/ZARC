/* SPDX-License-Identifier: MIT */
#include "sample_contract.h"
#include <assert.h>
#include <stddef.h>

int main(void)
{
    uint16_t output = 99u;
    assert(!wp01_view((struct wp01_sample){0}, &output));
    assert(output == 99u);
    assert(!wp01_view(wp01_source(0u), NULL));
    for (uint32_t i = 0; i <= UINT16_MAX; ++i) {
        assert(wp01_view(wp01_source((uint16_t)i), &output));
        assert(output == (i == UINT16_MAX ? i : i + 1u));
    }
    return 0;
}
