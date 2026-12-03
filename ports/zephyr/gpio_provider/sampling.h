/* SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors */
/* SPDX-License-Identifier: MIT */
#ifndef ZARC_GPIO_FIXTURE_SAMPLING_H
#define ZARC_GPIO_FIXTURE_SAMPLING_H

#include <zephyr/drivers/gpio.h>

#define FIXTURE_PIN DT_ALIAS(sw0)
extern const struct gpio_dt_spec fixture_button;
int fixture_configure(void);
int fixture_sample(const char *provenance);

#endif
