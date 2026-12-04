/* SPDX-License-Identifier: MIT */
#include <zephyr/kernel.h>
#include <zephyr/storage/flash_map.h>
#include <zephyr/sys/printk.h>
#include <string.h>
#include <stdint.h>
/* Destructive only within the board's dedicated storage partition.
 * Candidate SIL fixture; physical execution requires explicit erase authorization. */
int main(void)
{
    const struct flash_area *fa;
    uint8_t expected[32] __aligned(32);
    uint8_t observed[32] __aligned(32);
    if (flash_area_open(FIXED_PARTITION_ID(storage_partition),&fa)) {
        printk("ZARC-FLASH FAIL open\n"); return 1;
    }
    if (flash_area_erase(fa,0,fa->fa_size) ||
        flash_area_read(fa,0,observed,sizeof observed)) { goto fail; }
    for (unsigned int i=0;i<sizeof observed;i++) {
        if (observed[i]!=0xff) { goto fail; }
        expected[i]=(uint8_t)(i ^ 0xa5);
    }
    if (flash_area_write(fa,0,expected,sizeof expected) ||
        flash_area_read(fa,0,observed,sizeof observed) ||
        memcmp(expected,observed,sizeof expected)) { goto fail; }
    if (flash_area_erase(fa,0,fa->fa_size) ||
        flash_area_read(fa,0,observed,sizeof observed)) { goto fail; }
    for (unsigned int i=0;i<sizeof observed;i++) {
        if (observed[i]!=0xff) { goto fail; }
    }
    flash_area_close(fa);
    printk("ZARC-FLASH ERASE WRITE READ ERASE OK\n");
    return 0;
fail:
    flash_area_close(fa);
    printk("ZARC-FLASH FAIL\n");
    return 1;
}
