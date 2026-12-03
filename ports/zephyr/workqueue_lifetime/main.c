// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
#include <stdint.h>
#include <zephyr/kernel.h>
#include <zephyr/sys/printk.h>
#include <zephyr/ztest.h>

enum { RETAIN_LIMIT = 5, OFFERED = 7, WAIT_S = 5 };
K_THREAD_STACK_DEFINE(queue_stack, 2048);
K_SEM_DEFINE(blocker_entered, 0, 1);
K_SEM_DEFINE(blocker_release, 0, 1);
K_SEM_DEFINE(blocker_exited, 0, 1);
K_SEM_DEFINE(worker_entered, 0, 1);
K_SEM_DEFINE(worker_release, 0, 1);

static struct k_work_q queue;
static struct k_work blocker;
static struct k_work work;
static struct k_work_sync work_sync;

/* One owner may lease or retire. While leased the payload is immutable;
 * only the private worker reads it, and only after submission. */
static struct {
    bool leased;
    uint32_t generation;
    uint32_t value;
} buffer;
static unsigned retained, overflow, worker_runs;
static uint32_t seen_generation, seen_value;
static int blocker_wait, worker_wait;

static bool acquire(uint32_t generation, uint32_t value)
{
    if (buffer.leased) {
        return false;
    }
    buffer.leased = true;
    buffer.generation = generation;
    buffer.value = value;
    return true;
}

static int offer_occurrence(void)
{
    /* Single fixture producer owns both counters. Coalescing of work never
     * alters accounting; this input only bounds retained occurrences. */
    if (retained < RETAIN_LIMIT) {
        ++retained;
    } else {
        ++overflow;
    }
    return k_work_submit_to_queue(&queue, &work);
}

static void block_queue(struct k_work *item)
{
    ARG_UNUSED(item);
    k_sem_give(&blocker_entered);
    blocker_wait = k_sem_take(&blocker_release, K_SECONDS(WAIT_S));
    k_sem_give(&blocker_exited);
}

static void consume(struct k_work *item)
{
    ARG_UNUSED(item);
    k_sem_give(&worker_entered);
    worker_wait = k_sem_take(&worker_release, K_SECONDS(WAIT_S));
    seen_generation = buffer.generation;
    seen_value = buffer.value;
    ++worker_runs;
}

static void pause_queue(void)
{
    zassert_equal(k_work_submit_to_queue(&queue, &blocker), 1);
    zassert_equal(k_sem_take(&blocker_entered, K_SECONDS(WAIT_S)), 0);
}

static void resume_queue(void)
{
    k_sem_give(&blocker_release);
    zassert_equal(k_sem_take(&blocker_exited, K_SECONDS(WAIT_S)), 0);
    zassert_equal(blocker_wait, 0);
}

ZTEST(zarc_occurrences, test_coalescing_and_buffer_lifetime)
{
    k_work_queue_init(&queue);
    k_work_queue_start(&queue, queue_stack, K_THREAD_STACK_SIZEOF(queue_stack),
                       5, NULL);
    k_work_init(&blocker, block_queue);
    k_work_init(&work, consume);

    pause_queue();
    zassert_true(acquire(1, UINT32_C(0x1234)));
    for (unsigned i = 0; i < OFFERED; ++i) {
        zassert_equal(offer_occurrence(), i == 0 ? 1 : 0);
    }
    zassert_false(acquire(2, UINT32_C(0xffff)));
    zassert_equal(retained, RETAIN_LIMIT);
    zassert_equal(overflow, OFFERED - RETAIN_LIMIT);
    resume_queue();

    zassert_equal(k_sem_take(&worker_entered, K_SECONDS(WAIT_S)), 0);
    zassert_false(acquire(2, UINT32_C(0xffff)));
    k_sem_give(&worker_release);
    (void)k_work_flush(&work, &work_sync);
    buffer.leased = false;
    zassert_equal(worker_wait, 0);
    zassert_equal(worker_runs, 1);
    zassert_equal(seen_generation, 1);
    zassert_equal(seen_value, UINT32_C(0x1234));

    pause_queue();
    zassert_true(acquire(2, UINT32_C(0x5678)));
    zassert_equal(k_work_submit_to_queue(&queue, &work), 1);
    zassert_false(acquire(3, UINT32_C(0xffff)));
    /* The blocker, not a pending-state snapshot, proves the item cannot
     * already be running. Never retire storage on a cancellation request. */
    zassert_true(k_work_cancel_sync(&work, &work_sync));
    buffer.leased = false;
    resume_queue();
    zassert_equal(worker_runs, 1);

    zassert_true(acquire(3, UINT32_C(0x9abc)));
    zassert_equal(k_work_submit_to_queue(&queue, &work), 1);
    zassert_equal(k_sem_take(&worker_entered, K_SECONDS(WAIT_S)), 0);
    k_sem_give(&worker_release);
    (void)k_work_flush(&work, &work_sync);
    buffer.leased = false;
    zassert_equal(worker_wait, 0);
    zassert_equal(worker_runs, 2);
    zassert_equal(seen_generation, 3);
    zassert_equal(seen_value, UINT32_C(0x9abc));
    zassert_true(k_work_queue_drain(&queue, true) >= 0);
    printk("ZARC_WORKQUEUE_OK offered=%u retained=%u overflow=%u runs=%u canceled_generation=2\n",
           (unsigned)OFFERED, retained, overflow, worker_runs);
}

ZTEST_SUITE(zarc_occurrences, NULL, NULL, NULL, NULL, NULL);
