/* SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors */
/* SPDX-License-Identifier: MIT */
#include <errno.h>
#include <zephyr/sys/printk.h>
#include "sampling.h"

const struct gpio_dt_spec fixture_button = GPIO_DT_SPEC_GET(FIXTURE_PIN, gpios);

int fixture_configure(void)
{
    if (!gpio_is_ready_dt(&fixture_button)) {
        return -ENODEV;
    }
    return gpio_pin_configure_dt(&fixture_button, GPIO_INPUT);
}

int fixture_sample(const char *provenance)
{
    int value = gpio_pin_get_dt(&fixture_button);
    if (value >= 0) {
        printk("ZARC_GPIO_SAMPLE %s %d\n", provenance, value);
    }
    return value;
}
