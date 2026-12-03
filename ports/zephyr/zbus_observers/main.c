// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
#include <errno.h>
#include <stdint.h>
#include <zephyr/kernel.h>
#include <zephyr/sys/printk.h>
#include <zephyr/zbus/zbus.h>
#include <zephyr/ztest.h>

enum { NOTIFICATION_SLOTS = 1, WAIT_MS = 15, STOP_MS = 500 };
K_THREAD_STACK_DEFINE(subscriber_stack, 2048);
K_SEM_DEFINE(allow_consumer, 0, 1);
static struct k_thread subscriber_thread;
static k_tid_t publisher;
static unsigned inline_calls, wrong_context;
static uint32_t listener_last;
static int64_t listener_max_ticks;
static bool subscriber_context_ok;
static int consumer_rc, read_rc, empty_rc;
static int64_t empty_ticks;
static uint32_t consumed;
static const struct zbus_channel *consumer_channel;

static void inspect(const struct zbus_channel *chan)
{
    const int64_t start = k_uptime_ticks();
    if (k_current_get() != publisher || k_is_in_isr()) {
        ++wrong_context;
    }
    const uint32_t *value = zbus_chan_const_msg(chan);
    listener_last = *value;
    ++inline_calls;
    const int64_t elapsed = k_uptime_ticks() - start;
    if (elapsed > listener_max_ticks) {
        listener_max_ticks = elapsed;
    }
}

ZBUS_LISTENER_DEFINE(inline_observer, inspect);
ZBUS_SUBSCRIBER_DEFINE(queued_observer, NOTIFICATION_SLOTS);
ZBUS_CHAN_DEFINE(reference_channel, uint32_t, NULL, NULL,
                 ZBUS_OBSERVERS(inline_observer, queued_observer), ZBUS_MSG_INIT(0));

static void consume(void *a, void *b, void *c)
{
    ARG_UNUSED(a);
    ARG_UNUSED(b);
    ARG_UNUSED(c);
    subscriber_context_ok = !k_is_in_isr() && k_current_get() != publisher;
    consumer_rc = k_sem_take(&allow_consumer, K_MSEC(STOP_MS));
    if (consumer_rc != 0) {
        return;
    }
    consumer_rc = zbus_sub_wait(&queued_observer, &consumer_channel, K_MSEC(WAIT_MS));
    if (consumer_rc != 0) {
        return;
    }
    read_rc = zbus_chan_read(consumer_channel, &consumed, K_NO_WAIT);
    const struct zbus_channel *unused = NULL;
    const int64_t start = k_uptime_ticks();
    empty_rc = zbus_sub_wait(&queued_observer, &unused, K_MSEC(WAIT_MS));
    empty_ticks = k_uptime_ticks() - start;
}

ZTEST(zarc_zbus, test_observer_context_budget_and_notification_timeout)
{
    publisher = k_current_get();
    zassert_false(k_is_in_isr());
    k_tid_t id = k_thread_create(&subscriber_thread, subscriber_stack,
        K_THREAD_STACK_SIZEOF(subscriber_stack), consume, NULL, NULL, NULL, 5, 0, K_NO_WAIT);
    uint32_t value = 11;
    const int64_t immediate_start = k_uptime_ticks();
    zassert_equal(zbus_chan_pub(&reference_channel, &value, K_NO_WAIT), 0);
    const int64_t immediate_ticks = k_uptime_ticks() - immediate_start;
    zassert_equal(inline_calls, 1);
    zassert_equal(listener_last, value);

    value = 22;
    const int64_t full_start = k_uptime_ticks();
    zassert_equal(zbus_chan_pub(&reference_channel, &value, K_MSEC(WAIT_MS)), -EAGAIN);
    const int64_t full_ticks = k_uptime_ticks() - full_start;
    zassert_equal(inline_calls, 2);
    zassert_equal(listener_last, value);
    zassert_equal(wrong_context, 0);
    k_sem_give(&allow_consumer);
    zassert_equal(k_thread_join(id, K_MSEC(STOP_MS)), 0);

    zassert_true(subscriber_context_ok);
    zassert_equal(consumer_rc, 0);
    zassert_equal_ptr(consumer_channel, &reference_channel);
    zassert_equal(read_rc, 0);
    /* Notification was queued for 11, but subscriber reads latest channel value. */
    zassert_equal(consumed, 22);
    zassert_equal(empty_rc, -EAGAIN);
    const int64_t minimum_ticks = (int64_t)k_ms_to_ticks_floor64(WAIT_MS);
    const int64_t stop_ticks = (int64_t)k_ms_to_ticks_ceil64(STOP_MS);
    zassert_true(minimum_ticks > 0);
    zassert_true(full_ticks >= minimum_ticks && full_ticks < stop_ticks);
    zassert_true(empty_ticks >= minimum_ticks && empty_ticks < stop_ticks);
    printk("ZARC_ZBUS_OK listeners=2 slots=1 latest=22 full_timeout=1 empty_timeout=1 "
           "immediate_ticks=%u listener_max_ticks=%u full_ticks=%u empty_ticks=%u\n",
           (unsigned)immediate_ticks, (unsigned)listener_max_ticks,
           (unsigned)full_ticks, (unsigned)empty_ticks);
}

ZTEST_SUITE(zarc_zbus, NULL, NULL, NULL, NULL, NULL);
