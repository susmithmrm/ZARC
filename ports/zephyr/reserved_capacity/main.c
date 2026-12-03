// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
#include <errno.h>
#include <stdint.h>
#include <zephyr/kernel.h>
#include <zephyr/sys/printk.h>
#include <zephyr/ztest.h>

enum { PHASES = 4, BULK_PER_PHASE = 256, BULK_CAPACITY = 8, CORE_CAPACITY = 2 };
K_MSGQ_DEFINE(bulk_requests, sizeof(uint32_t), BULK_CAPACITY, 4);
K_MSGQ_DEFINE(core_requests, sizeof(uint32_t), CORE_CAPACITY, 4);
K_THREAD_STACK_DEFINE(bulk_stack, 2048);
K_SEM_DEFINE(bulk_mid, 0, 1);
K_SEM_DEFINE(core_filled, 0, 1);
K_SEM_DEFINE(bulk_done, 0, 1);
K_SEM_DEFINE(phase_drained, 0, 1);
static struct k_thread producer;
static unsigned bulk_accepted, bulk_dropped, bulk_unexpected;

static void flood(void *a, void *b, void *c)
{
    ARG_UNUSED(a);
    ARG_UNUSED(b);
    ARG_UNUSED(c);
    for (unsigned phase = 0; phase < PHASES; ++phase) {
        for (unsigned offer = 0; offer < BULK_PER_PHASE; ++offer) {
            uint32_t message = phase * BULK_PER_PHASE + offer;
            const int rc = k_msgq_put(&bulk_requests, &message, K_NO_WAIT);
            if (rc == 0) {
                ++bulk_accepted;
            } else if (rc == -ENOMSG) {
                ++bulk_dropped;
            } else {
                ++bulk_unexpected;
            }
            if (offer == BULK_PER_PHASE / 2 - 1) {
                k_sem_give(&bulk_mid);
                if (k_sem_take(&core_filled, K_SECONDS(5)) != 0) {
                    return;
                }
            }
        }
        k_sem_give(&bulk_done);
        if (k_sem_take(&phase_drained, K_SECONDS(5)) != 0) {
            return;
        }
    }
}

ZTEST(zarc_reserved_capacity, test_core_admission_under_bulk_saturation)
{
    k_tid_t id = k_thread_create(&producer, bulk_stack, K_THREAD_STACK_SIZEOF(bulk_stack),
                                  flood, NULL, NULL, NULL, 5, 0, K_NO_WAIT);
    unsigned core_admitted = 0, core_refused = 0;
    for (unsigned phase = 0; phase < PHASES; ++phase) {
        zassert_equal(k_sem_take(&bulk_mid, K_SECONDS(5)), 0);
        zassert_equal(k_msgq_num_used_get(&bulk_requests), BULK_CAPACITY);
        zassert_equal(k_msgq_num_used_get(&core_requests), 0);
        for (unsigned slot = 0; slot < CORE_CAPACITY; ++slot) {
            uint32_t message = 0xc0000000u + phase * CORE_CAPACITY + slot;
            zassert_equal(k_msgq_put(&core_requests, &message, K_NO_WAIT), 0);
            ++core_admitted;
        }
        uint32_t excess = UINT32_MAX;
        zassert_equal(k_msgq_put(&core_requests, &excess, K_NO_WAIT), -ENOMSG);
        ++core_refused;
        k_sem_give(&core_filled);
        zassert_equal(k_sem_take(&bulk_done, K_SECONDS(5)), 0);
        /* Neither class borrowed capacity or displaced accepted requests. */
        zassert_equal(k_msgq_num_used_get(&bulk_requests), BULK_CAPACITY);
        zassert_equal(k_msgq_num_used_get(&core_requests), CORE_CAPACITY);
        for (unsigned slot = 0; slot < CORE_CAPACITY; ++slot) {
            uint32_t message;
            zassert_equal(k_msgq_get(&core_requests, &message, K_NO_WAIT), 0);
            zassert_equal(message, 0xc0000000u + phase * CORE_CAPACITY + slot);
        }
        for (unsigned slot = 0; slot < BULK_CAPACITY; ++slot) {
            uint32_t message;
            zassert_equal(k_msgq_get(&bulk_requests, &message, K_NO_WAIT), 0);
            zassert_equal(message, phase * BULK_PER_PHASE + slot);
        }
        k_sem_give(&phase_drained);
    }
    zassert_equal(k_thread_join(id, K_SECONDS(5)), 0);
    zassert_equal(bulk_unexpected, 0);
    zassert_equal(bulk_accepted, PHASES * BULK_CAPACITY);
    zassert_equal(bulk_dropped, PHASES * (BULK_PER_PHASE - BULK_CAPACITY));
    zassert_equal(core_admitted, PHASES * CORE_CAPACITY);
    zassert_equal(core_refused, PHASES);
    printk("ZARC_RESERVED_OK phases=%u bulk_accepted=%u bulk_dropped=%u core_admitted=%u core_refused=%u\n",
           (unsigned)PHASES, bulk_accepted, bulk_dropped, core_admitted, core_refused);
}

ZTEST_SUITE(zarc_reserved_capacity, NULL, NULL, NULL, NULL, NULL);
