/* SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors */
/* SPDX-License-Identifier: MIT */
#include <zephyr/sys/util.h>
#include "sampling.h"

BUILD_ASSERT(!DT_NODE_HAS_COMPAT(DT_GPIO_CTLR(FIXTURE_PIN, gpios), zephyr_gpio_emul),
             "board provider cannot bind the emulator");

int main(void)
{
    int status = fixture_configure();
    if (status != 0) {
        return status;
    }
    /* Passive read of the board's existing button only. No controller outputs. */
    return fixture_sample("BOARD_INPUT") < 0 ? 1 : 0;
}
