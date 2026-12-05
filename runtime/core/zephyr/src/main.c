/* SPDX-License-Identifier: MIT */
#include <zephyr/kernel.h>
#include <zephyr/sys/printk.h>
int zarc_core_test(void);
int main(void)
{
    int result=zarc_core_test();
    size_t unused=0;
    int err=k_thread_stack_space_get(k_current_get(),&unused);
    if (!err) printk("ZARC-CORE STACK UNUSED %u\n",(unsigned int)unused);
    else printk("ZARC-CORE STACK UNAVAILABLE %d\n",err);
    printk("ZARC-CORE EXIT %d\n",result);
    return result;
}
