// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
#include <errno.h>
#include <stdint.h>
#include <zephyr/irq.h>
#include <zephyr/kernel.h>
#include <zephyr/sys/atomic.h>
#include <zephyr/sys/printk.h>
#include <zephyr/task_wdt/task_wdt.h>
#include <zephyr/ztest.h>

enum { RELOAD_MS = 500, PROGRESS_MS = 200, SURVIVE_MS = 350 };
struct progress { uint32_t seq, completed; };
K_MSGQ_DEFINE(progress_reports, sizeof(struct progress), 2, 4);
K_SEM_DEFINE(second_generation, 0, 1);
K_SEM_DEFINE(expired, 0, 1);
K_THREAD_STACK_DEFINE(worker_stack, 2048);
static struct k_thread worker_context;
static k_tid_t owner;
static int channel, denied_worker, worker_status;
static uint32_t last_completed;
static unsigned feeds;
static atomic_t expiry_count;
static atomic_t expired_channel;
static atomic_t expired_in_isr;

static int report_progress(struct progress report)
{
    if (k_current_get() != owner) {
        return -EPERM;
    }
    if (atomic_get(&expiry_count) != 0) {
        return -ECANCELED;
    }
    if (report.completed != report.seq) {
        return -EINVAL;
    }
    if (last_completed == UINT32_MAX || report.seq != last_completed + 1U) {
        return -EALREADY;
    }
    /* In this UP fixture, do not allow the timer ISR to latch expiry
     * between the last check and a feed. This is not an SMP API. */
    const unsigned key = irq_lock();
    const int rc = atomic_get(&expiry_count) == 0 ? task_wdt_feed(channel) : -ECANCELED;
    irq_unlock(key);
    if (rc == 0) {
        last_completed = report.seq;
        ++feeds;
    }
    return rc;
}

static void on_expiry(int id, void *data)
{
    ARG_UNUSED(data);
    atomic_set(&expired_channel, id);
    atomic_set(&expired_in_isr, k_is_in_isr());
    atomic_inc(&expiry_count);
    k_sem_give(&expired);
}

static void worker(void *a, void *b, void *c)
{
    ARG_UNUSED(a);
    ARG_UNUSED(b);
    ARG_UNUSED(c);
    struct progress report = {1, 1};
    /* Adversarial fixture input: even a plausible pair cannot feed directly. */
    denied_worker = report_progress(report);
    worker_status = k_msgq_put(&progress_reports, &report, K_NO_WAIT);
    if (worker_status != 0) {
        return;
    }
    worker_status = k_sem_take(&second_generation, K_SECONDS(5));
    if (worker_status == 0) {
        report = (struct progress){2, 2};
        worker_status = k_msgq_put(&progress_reports, &report, K_NO_WAIT);
    }
}

ZTEST(zarc_watchdog, test_owner_progress_and_native_expiry)
{
    owner = k_current_get();
    zassert_equal(task_wdt_init(NULL), 0);
    channel = task_wdt_add(RELOAD_MS, on_expiry, NULL);
    zassert_true(channel >= 0);
    k_tid_t id = k_thread_create(&worker_context, worker_stack,
        K_THREAD_STACK_SIZEOF(worker_stack), worker, NULL, NULL, NULL, 5, 0, K_NO_WAIT);
    struct progress report;
    zassert_equal(k_msgq_get(&progress_reports, &report, K_MSEC(PROGRESS_MS)), 0);
    zassert_equal(denied_worker, -EPERM);
    k_sleep(K_MSEC(PROGRESS_MS));
    zassert_equal(report_progress(report), 0);
    zassert_equal(report_progress(report), -EALREADY);
    zassert_equal(report_progress((struct progress){2, 1}), -EINVAL);
    k_sleep(K_MSEC(PROGRESS_MS));
    k_sem_give(&second_generation);
    zassert_equal(k_msgq_get(&progress_reports, &report, K_MSEC(PROGRESS_MS)), 0);
    zassert_equal(report_progress(report), 0);
    zassert_equal(k_thread_join(id, K_MSEC(PROGRESS_MS)), 0);
    zassert_equal(worker_status, 0);

    /* With no further worker execution, continued supervisor polls must not
     * reload. The final genuine feed extends beyond the first feed deadline. */
    zassert_equal(report_progress(report), -EALREADY);
    zassert_equal(k_sem_take(&expired, K_MSEC(SURVIVE_MS)), -EAGAIN);
    zassert_equal(report_progress((struct progress){3, 2}), -EINVAL);
    zassert_equal(k_sem_take(&expired, K_MSEC(RELOAD_MS)), 0);
    zassert_equal(atomic_get(&expired_channel), channel);
    zassert_equal(atomic_get(&expired_in_isr), 1);
    zassert_equal(atomic_get(&expiry_count), 1);
    zassert_equal(report_progress((struct progress){3, 3}), -ECANCELED);
    zassert_equal(feeds, 2);
    zassert_equal(task_wdt_delete(channel), 0);
    printk("ZARC_WATCHDOG_OK feeds=%u expiries=%u callback_isr=1 hardware=0\n",
           feeds, (unsigned)atomic_get(&expiry_count));
}

ZTEST_SUITE(zarc_watchdog, NULL, NULL, NULL, NULL, NULL);
