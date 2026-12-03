// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
#include <errno.h>
#include <stdint.h>
#include <zephyr/kernel.h>
#include <zephyr/sys/printk.h>
#include <zephyr/ztest.h>

enum { OWNER_COUNT = 3, QUEUE_SLOTS = 3, STOP_MS = 500 };
enum profile { SUMMARY = 1, DETAILED = 2 };
struct intent { k_tid_t sender; uint32_t epoch; enum profile value; };
static struct k_thread requesters[OWNER_COUNT];
K_THREAD_STACK_ARRAY_DEFINE(stacks, OWNER_COUNT, 2048);
K_SEM_DEFINE(first, 0, 1);
K_SEM_DEFINE(second, 0, 1);
K_SEM_DEFINE(third, 0, 1);
K_SEM_DEFINE(ack, 0, 1);
K_MSGQ_DEFINE(intents, sizeof(struct intent), QUEUE_SLOTS, sizeof(void *));
static struct k_sem *const inbox[OWNER_COUNT] = { &first, &second, &third };
static const unsigned priority[OWNER_COUNT] = { 2, 1, 1 };
static enum profile current_profile = SUMMARY;
static struct { uint32_t epoch; enum profile value; bool stop; int result; } staged;

static void producer(void *a, void *b, void *c)
{
    ARG_UNUSED(b);
    ARG_UNUSED(c);
    struct k_sem *gate = a;
    for (;;) {
        if (k_sem_take(gate, K_SECONDS(5)) != 0) {
            return;
        }
        if (staged.stop) {
            k_sem_give(&ack);
            return;
        }
        const struct intent outgoing = {k_current_get(), staged.epoch, staged.value};
        staged.result = k_msgq_put(&intents, &outgoing, K_NO_WAIT);
        k_sem_give(&ack);
    }
}

static void submit(unsigned sender, uint32_t epoch, enum profile value)
{
    staged.epoch = epoch;
    staged.value = value;
    k_sem_give(inbox[sender]);
    zassert_equal(k_sem_take(&ack, K_MSEC(STOP_MS)), 0);
    zassert_equal(staged.result, 0);
}

static int requester(k_tid_t sender)
{
    for (unsigned i = 0; i < OWNER_COUNT; ++i) {
        if (sender == &requesters[i]) {
            return (int)i;
        }
    }
    return -1;
}

static int arbitrate(uint32_t epoch, unsigned batch_size)
{
    if (batch_size == 0 || batch_size > QUEUE_SLOTS) {
        return -EINVAL;
    }
    unsigned seen = 0, best = 0;
    enum profile selected = SUMMARY;
    bool conflict = false;
    bool invalid = false, stale = false, duplicate = false;
    for (unsigned i = 0; i < batch_size; ++i) {
        struct intent input;
        const int rc = k_msgq_get(&intents, &input, K_NO_WAIT);
        if (rc != 0) {
            return rc;
        }
        const int who = requester(input.sender);
        if (who < 0 || (input.value != SUMMARY && input.value != DETAILED)) {
            invalid = true;
        } else if (input.epoch != epoch) {
            stale = true;
        } else if ((seen & (1u << who)) != 0u) {
            duplicate = true;
        } else {
            seen |= 1u << who;
            if (priority[who] > best) {
                best = priority[who];
                selected = input.value;
                conflict = false;
            } else if (priority[who] == best && input.value != selected) {
                conflict = true;
            }
        }
    }
    if (invalid) {
        return -EINVAL;
    }
    if (stale) {
        return -ESTALE;
    }
    if (duplicate) {
        return -EALREADY;
    }
    if (conflict) {
        return -EAGAIN;
    }
    current_profile = selected;
    return 0;
}

ZTEST(zarc_arbitration, test_precedence_is_independent_of_arrival)
{
    static const unsigned permutations[][3] = {
        {0, 1, 2}, {0, 2, 1}, {1, 0, 2}, {1, 2, 0}, {2, 0, 1}, {2, 1, 0}
    };
    for (unsigned i = 0; i < OWNER_COUNT; ++i) {
        (void)k_thread_create(&requesters[i], stacks[i], K_THREAD_STACK_SIZEOF(stacks[i]),
                              producer, inbox[i], NULL, NULL, 5, 0, K_NO_WAIT);
    }
    uint32_t epoch = 0;
    for (unsigned p = 0; p < ARRAY_SIZE(permutations); ++p) {
        ++epoch;
        current_profile = SUMMARY;
        for (unsigned i = 0; i < OWNER_COUNT; ++i) {
            const unsigned id = permutations[p][i];
            submit(id, epoch, id == 1 ? SUMMARY : DETAILED);
        }
        zassert_equal(arbitrate(epoch, OWNER_COUNT), 0);
        zassert_equal(current_profile, DETAILED);
    }
    for (unsigned p = 0; p < 2; ++p) {
        ++epoch;
        submit(1 + p, epoch, p == 0 ? SUMMARY : DETAILED);
        submit(2 - p, epoch, p == 0 ? DETAILED : SUMMARY);
        zassert_equal(arbitrate(epoch, 2), -EAGAIN);
        zassert_equal(current_profile, DETAILED);
    }
    ++epoch;
    submit(1, epoch, SUMMARY);
    submit(2, epoch, SUMMARY);
    zassert_equal(arbitrate(epoch, 2), 0);
    zassert_equal(current_profile, SUMMARY);
    ++epoch;
    submit(0, epoch, DETAILED);
    submit(1, epoch - 1, DETAILED);
    zassert_equal(arbitrate(epoch, 2), -ESTALE);
    zassert_equal(current_profile, SUMMARY);
    ++epoch;
    submit(0, epoch, DETAILED);
    submit(0, epoch, DETAILED);
    zassert_equal(arbitrate(epoch, 2), -EALREADY);
    zassert_equal(current_profile, SUMMARY);
    zassert_equal(k_msgq_num_used_get(&intents), 0);

    staged.stop = true;
    for (unsigned i = 0; i < OWNER_COUNT; ++i) {
        k_sem_give(inbox[i]);
        zassert_equal(k_sem_take(&ack, K_MSEC(STOP_MS)), 0);
        zassert_equal(k_thread_join(&requesters[i], K_MSEC(STOP_MS)), 0);
    }
    printk("ZARC_ARBITRATION_OK permutations=6 ties=2 agreement=1 stale=1 duplicate=1 slots=3\n");
}

ZTEST_SUITE(zarc_arbitration, NULL, NULL, NULL, NULL, NULL);
