// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
#include <errno.h>
#include <stdint.h>
#include <zephyr/irq_offload.h>
#include <zephyr/kernel.h>
#include <zephyr/sys/printk.h>
#include <zephyr/ztest.h>

enum { CAPACITY = 4, FIRST_BURST = 16, AFTER_DRAIN = 1 };
K_MSGQ_DEFINE(irq_records, sizeof(uint32_t), CAPACITY, 4);

/* Serialized fixture, driven only by synchronous IRQ offload. No concurrent
 * driver, nested IRQ or shared producer updates these test counters. */
static uint32_t attempted, accepted, overflow, wrong_context, unexpected;
static uint32_t min_cycles = UINT32_MAX;
static uint32_t max_cycles;

static void record_irq(const void *argument)
{
    const uint32_t started = k_cycle_get_32();
    if (!k_is_in_isr()) {
        ++wrong_context;
        return;
    }
    ++attempted;
    const int rc = k_msgq_put(&irq_records, argument, K_NO_WAIT);
    if (rc == 0) {
        ++accepted;
    } else if (rc == -ENOMSG) {
        ++overflow;
    } else {
        ++unexpected;
    }
    /* Unsigned subtraction tolerates one counter wrap. This window
     * deliberately excludes IRQ entry/exit and the sample bookkeeping. */
    const uint32_t elapsed = k_cycle_get_32() - started;
    if (elapsed < min_cycles) {
        min_cycles = elapsed;
    }
    if (elapsed > max_cycles) {
        max_cycles = elapsed;
    }
}

ZTEST(zarc_isr_budget, test_bounded_isr_queue_handoff)
{
    zassert_false(k_is_in_isr());
    for (uint32_t sequence = 0; sequence < FIRST_BURST; ++sequence) {
        irq_offload(record_irq, &sequence);
    }
    zassert_equal(k_msgq_num_used_get(&irq_records), CAPACITY);
    zassert_equal(attempted, FIRST_BURST);
    zassert_equal(accepted, CAPACITY);
    zassert_equal(overflow, FIRST_BURST - CAPACITY);
    zassert_equal(wrong_context, 0);
    zassert_equal(unexpected, 0);
    for (uint32_t expected = 0; expected < CAPACITY; ++expected) {
        uint32_t record;
        zassert_equal(k_msgq_get(&irq_records, &record, K_NO_WAIT), 0);
        zassert_equal(record, expected);
    }
    uint32_t sequence = FIRST_BURST;
    irq_offload(record_irq, &sequence);
    uint32_t record;
    zassert_equal(k_msgq_get(&irq_records, &record, K_NO_WAIT), 0);
    zassert_equal(record, sequence);
    zassert_equal(k_msgq_num_used_get(&irq_records), 0);
    zassert_equal(attempted, FIRST_BURST + AFTER_DRAIN);
    zassert_equal(accepted, CAPACITY + AFTER_DRAIN);
    zassert_equal(overflow, FIRST_BURST - CAPACITY);
    zassert_equal(wrong_context, 0);
    zassert_equal(unexpected, 0);
    zassert_true(min_cycles <= max_cycles);
    printk("ZARC_ISR_OK attempts=%u accepted=%u overflow=%u min_cycles=%u max_cycles=%u\n",
           (unsigned)attempted, (unsigned)accepted, (unsigned)overflow,
           (unsigned)min_cycles, (unsigned)max_cycles);
}

ZTEST_SUITE(zarc_isr_budget, NULL, NULL, NULL, NULL, NULL);
