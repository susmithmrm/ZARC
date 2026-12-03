/* SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors */
/* SPDX-License-Identifier: MIT */
#include <zephyr/drivers/gpio/gpio_emul.h>
#include <zephyr/sys/util.h>
#include <zephyr/ztest.h>
#include "sampling.h"

BUILD_ASSERT(DT_NODE_HAS_COMPAT(DT_GPIO_CTLR(FIXTURE_PIN, gpios), zephyr_gpio_emul),
             "virtual fixture must bind the native emulator");

ZTEST(zarc_gpio_fixture, test_sample_actual_emulated_gpio)
{
    zassert_equal(fixture_configure(), 0);
    for (int bit = 0; bit <= 1; ++bit) {
        zassert_equal(gpio_emul_input_set(fixture_button.port, fixture_button.pin, bit), 0);
        zassert_equal(fixture_sample("SIMULATED"), bit);
    }
}

ZTEST_SUITE(zarc_gpio_fixture, NULL, NULL, NULL, NULL, NULL);
