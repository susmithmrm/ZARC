/* SPDX-License-Identifier: MIT */
#include <zephyr/kernel.h>
#include <zephyr/drivers/watchdog.h>
#include <zephyr/sys/printk.h>

int main(void)
{
    const struct device *dev = DEVICE_DT_GET(DT_ALIAS(watchdog0));
    const struct wdt_timeout_cfg config = {
        .window = {.min = 0, .max = 1000},
        .callback = NULL,
        .flags = WDT_FLAG_RESET_SOC,
    };
    printk("ZARC-WDT BOOT\n");
    if (!device_is_ready(dev)) { printk("ZARC-WDT FAIL device\n"); return 1; }
    int channel = wdt_install_timeout(dev, &config);
    if (channel < 0) { printk("ZARC-WDT FAIL install %d\n", channel); return 1; }
    int err = wdt_setup(dev, 0);
    if (err) { printk("ZARC-WDT FAIL setup %d\n", err); return 1; }
    for (int i = 0; i < 5; i++) {
        err = wdt_feed(dev, channel);
        if (err) { printk("ZARC-WDT FAIL feed %d\n", err); return 1; }
        printk("ZARC-WDT FED %d\n", i);
        k_msleep(50);
    }
    printk("ZARC-WDT STARVING\n");
    for (;;) { k_msleep(100); }
}
