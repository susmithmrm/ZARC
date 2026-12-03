// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
#include <errno.h>
#include <stdint.h>
#include <zephyr/kernel.h>
#include <zephyr/sys/printk.h>
#include <zephyr/ztest.h>

enum { OUTER = 1, INNER = 2, HIGH = 3, LOW = 7, WAIT_S = 5 };
K_MUTEX_DEFINE(outer);
K_MUTEX_DEFINE(inner);
K_THREAD_STACK_DEFINE(holder_stack, 2048);
K_THREAD_STACK_DEFINE(waiter_stack, 2048);
K_SEM_DEFINE(holder_ready, 0, 1);
K_SEM_DEFINE(release_holder, 0, 1);
static struct k_thread holder;
static struct k_thread waiter;
static int holder_status, waiter_status, restored_priority;
static int64_t hold_ticks, blocked_ticks;

/* This token is owned by a single fixture thread. Values of rank and mask
 * are internal; only the checked wrappers touch these two mutexes. */
struct lock_scope { unsigned mask; };

static struct k_mutex *lock_at(unsigned rank)
{
    return rank == OUTER ? &outer : rank == INNER ? &inner : NULL;
}

static int take(struct lock_scope *scope, unsigned rank, k_timeout_t timeout)
{
    struct k_mutex *mutex = lock_at(rank);
    if (mutex == NULL) {
        return -EINVAL;
    }
    const unsigned bit = 1u << rank;
    if (scope->mask >= bit) {
        return -EDEADLK;
    }
    const int rc = k_mutex_lock(mutex, timeout);
    if (rc == 0) {
        scope->mask |= bit;
    }
    return rc;
}

static int release(struct lock_scope *scope, unsigned rank)
{
    struct k_mutex *mutex = lock_at(rank);
    if (mutex == NULL) {
        return -EINVAL;
    }
    const unsigned bit = 1u << rank;
    if ((scope->mask & bit) == 0 || scope->mask >= (bit << 1)) {
        return -EINVAL;
    }
    const int rc = k_mutex_unlock(mutex);
    if (rc == 0) {
        scope->mask &= ~bit;
    }
    return rc;
}

static void hold(void *a, void *b, void *c)
{
    ARG_UNUSED(a);
    ARG_UNUSED(b);
    ARG_UNUSED(c);
    struct lock_scope scope = {0};
    holder_status = take(&scope, OUTER, K_NO_WAIT);
    if (holder_status != 0) {
        return;
    }
    const int64_t started = k_uptime_ticks();
    k_sem_give(&holder_ready);
    /* Intentional test gate, not a workload dependency or remote/I/O wait. */
    holder_status = k_sem_take(&release_holder, K_SECONDS(WAIT_S));
    hold_ticks = k_uptime_ticks() - started;
    const int unlocked = release(&scope, OUTER);
    if (holder_status == 0) {
        holder_status = unlocked;
    }
    restored_priority = k_thread_priority_get(k_current_get());
}

static void wait_for_lock(void *a, void *b, void *c)
{
    ARG_UNUSED(a);
    ARG_UNUSED(b);
    ARG_UNUSED(c);
    struct lock_scope scope = {0};
    const int64_t started = k_uptime_ticks();
    waiter_status = take(&scope, OUTER, K_SECONDS(WAIT_S));
    blocked_ticks = k_uptime_ticks() - started;
    if (waiter_status == 0) {
        waiter_status = release(&scope, OUTER);
    }
}

ZTEST(zarc_lock_contention, test_order_and_native_inheritance)
{
    struct lock_scope scope = {0};
    zassert_equal(take(&scope, INNER, K_NO_WAIT), 0);
    zassert_equal(take(&scope, OUTER, K_NO_WAIT), -EDEADLK);
    zassert_equal(take(&scope, INNER, K_NO_WAIT), -EDEADLK);
    zassert_equal(release(&scope, INNER), 0);
    zassert_equal(take(&scope, OUTER, K_NO_WAIT), 0);
    zassert_equal(take(&scope, INNER, K_NO_WAIT), 0);
    zassert_equal(release(&scope, OUTER), -EINVAL);
    zassert_equal(release(&scope, INNER), 0);
    zassert_equal(release(&scope, OUTER), 0);
    zassert_equal(scope.mask, 0);

    k_tid_t owner = k_thread_create(&holder, holder_stack, K_THREAD_STACK_SIZEOF(holder_stack),
                                    hold, NULL, NULL, NULL, LOW, 0, K_NO_WAIT);
    zassert_equal(k_sem_take(&holder_ready, K_SECONDS(WAIT_S)), 0);
    zassert_equal(k_thread_priority_get(owner), LOW);
    k_tid_t contender = k_thread_create(&waiter, waiter_stack, K_THREAD_STACK_SIZEOF(waiter_stack),
                                        wait_for_lock, NULL, NULL, NULL, HIGH, 0, K_NO_WAIT);
    int inherited = k_thread_priority_get(owner);
    for (unsigned attempt = 0; inherited != HIGH && attempt < 20; ++attempt) {
        k_sleep(K_TICKS(1));
        inherited = k_thread_priority_get(owner);
    }
    zassert_equal(inherited, HIGH);
    k_sleep(K_TICKS(2)); /* Measure a non-zero, fixture-imposed native interval. */
    k_sem_give(&release_holder);
    zassert_equal(k_thread_join(contender, K_SECONDS(WAIT_S)), 0);
    zassert_equal(k_thread_join(owner, K_SECONDS(WAIT_S)), 0);
    zassert_equal(holder_status, 0);
    zassert_equal(waiter_status, 0);
    zassert_equal(restored_priority, LOW);
    const int64_t fixture_limit = (int64_t)k_ms_to_ticks_ceil64(WAIT_S * 1000u);
    zassert_true(hold_ticks > 0 && hold_ticks < fixture_limit);
    zassert_true(blocked_ticks > 0 && blocked_ticks < fixture_limit);
    printk("ZARC_LOCK_OK order=checked before=%d inherited=%d restored=%d hold_ticks=%u wait_ticks=%u\n",
           LOW, inherited, restored_priority, (unsigned)hold_ticks, (unsigned)blocked_ticks);
}

ZTEST_SUITE(zarc_lock_contention, NULL, NULL, NULL, NULL, NULL);
