/* SPDX-License-Identifier: MIT */
#include <zephyr/kernel.h>
#include <zephyr/drivers/gpio.h>
#include <zephyr/sys/printk.h>

static const struct gpio_dt_spec led = GPIO_DT_SPEC_GET(DT_ALIAS(led0), gpios);
static const struct gpio_dt_spec button = GPIO_DT_SPEC_GET(DT_ALIAS(sw0), gpios);

int main(void)
{
    if (!gpio_is_ready_dt(&led) || !gpio_is_ready_dt(&button) ||
        gpio_pin_configure_dt(&led, GPIO_OUTPUT_INACTIVE) ||
        gpio_pin_configure_dt(&button, GPIO_INPUT)) {
        printk("ZARC-GPIO FAIL init\n");
        return 1;
    }
    int previous = -1;
    unsigned int seq = 0;
    printk("ZARC-GPIO READY\n");
    while (1) {
        int value = gpio_pin_get_dt(&button);
        if (value < 0 || (value != previous && gpio_pin_set_dt(&led, value))) {
            printk("ZARC-GPIO FAIL io\n");
            return 1;
        }
        if (value != previous) {
            /* Logical sequence only; no physical timestamp or authority claim. */
            printk("ZARC-GPIO %u button=%d led=%d\n", seq++, value, value);
            previous = value;
        }
        k_msleep(10);
    }
}
