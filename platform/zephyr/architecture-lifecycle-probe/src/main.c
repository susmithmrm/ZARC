/* SPDX-License-Identifier: MIT
 * Copyright (c) 2026 Susmith Manalil Radhakrishnan
 * Isolated native-simulator experiment: periodic progress and quiescence.
 * No product control, real device, external transport or WCET claim.
 */
#include <zephyr/kernel.h>
#include <zephyr/sys/printk.h>
#include <zephyr/ztest.h>
#include <stdbool.h>
#include <stdint.h>
#include <errno.h>

enum state { READY, QUIESCING, STOPPED, FAILED };
enum completion_status { EXPIRED, APPLIED };
struct request {
	uint64_t token;
	int64_t deadline;
};
struct completion {
	uint64_t token;
	enum completion_status status;
};
struct owner {
	enum state state;
	uint64_t token;
	bool pending;
	bool expiry_observed;
	bool feedback_valid;
	int64_t deadline;
	int64_t quiesce_deadline;
	uint32_t releases;
};

K_MSGQ_DEFINE(lifecycle_requests, sizeof(struct request), 1, 8);
K_MSGQ_DEFINE(lifecycle_completions, sizeof(struct completion), 1, 8);
K_SEM_DEFINE(provider_gate, 0, 1);
K_THREAD_STACK_DEFINE(lifecycle_stack, 2048);
static struct k_thread lifecycle_worker;
K_TIMER_DEFINE(owner_timer, NULL, NULL);

static void provider(void *a, void *b, void *c)
{
	ARG_UNUSED(a);
	ARG_UNUSED(b);
	ARG_UNUSED(c);
	struct request q;
	if (k_sem_take(&provider_gate, K_FOREVER) != 0 ||
	    k_msgq_get(&lifecycle_requests, &q, K_NO_WAIT) != 0) {
		return;
	}
	/* No device action: report only hypothetical eligibility at dequeue. */
	struct completion done = {q.token, k_uptime_get() >= q.deadline ? EXPIRED : APPLIED};
	(void)k_msgq_put(&lifecycle_completions, &done, K_NO_WAIT);
}

static int submit(struct owner *o, int64_t now, int64_t deadline)
{
	if (o->state != READY || o->pending) {
		return -EBUSY;
	}
	if (deadline <= now || o->token == UINT64_MAX) {
		return -EINVAL;
	}
	struct request q = {o->token + 1u, deadline};
	int rc = k_msgq_put(&lifecycle_requests, &q, K_NO_WAIT);
	if (rc == 0) {
		o->token = q.token;
		o->deadline = deadline;
		o->pending = true;
	}
	return rc;
}

static bool quiesce(struct owner *o, int64_t now, int64_t deadline)
{
	if (o->state != READY || deadline <= now) {
		return false;
	}
	o->state = QUIESCING;
	o->quiesce_deadline = deadline;
	return true;
}

/* Explicit result ownership: timeout alone never returns the slot. */
static bool complete(struct owner *o, struct completion done, int64_t now)
{
	if (!o->pending || done.token != o->token) {
		return false;
	}
	if (now >= o->deadline) {
		o->expiry_observed = true;
	}
	if (done.status != EXPIRED && done.status != APPLIED) {
		return false;
	}
	o->pending = false;
	/* Completion is not a readback. This experiment has no sample provider. */
	o->feedback_valid = false;
	return true;
}

static void release(struct owner *o, int64_t now)
{
	struct completion done;
	++o->releases;
	if (o->pending && now >= o->deadline) {
		o->expiry_observed = true;
		o->feedback_valid = false;
	}
	if (o->state == QUIESCING && now >= o->quiesce_deadline) {
		o->state = FAILED;
	}
	if (k_msgq_get(&lifecycle_completions, &done, K_NO_WAIT) == 0) {
		(void)complete(o, done, now);
	}
	if (o->state == QUIESCING && !o->pending) {
		o->state = STOPPED;
	}
}

ZTEST(zarc_lifecycle, test_periodic_progress_delayed_provider_and_quiesce)
{
	struct owner o = {.state = READY};
	k_msgq_purge(&lifecycle_requests);
	k_msgq_purge(&lifecycle_completions);
	k_sem_reset(&provider_gate);
	k_tid_t tid = k_thread_create(&lifecycle_worker, lifecycle_stack,
		K_THREAD_STACK_SIZEOF(lifecycle_stack), provider, NULL, NULL, NULL,
		K_PRIO_PREEMPT(5), 0, K_NO_WAIT);
	zassert_not_null(tid);
	int64_t start = k_uptime_get();
	zassert_equal(submit(&o, start, start + 8), 0);
	zassert_true(quiesce(&o, start, start + 500));
	k_timer_start(&owner_timer, K_MSEC(10), K_MSEC(10));
	int64_t prior = start;
	for (unsigned int i = 0; i < 3; ++i) {
		/* Wait for the periodic clock, never for the provider. */
		zassert_true(k_timer_status_sync(&owner_timer) > 0);
		int64_t now = k_uptime_get();
		zassert_true(now >= prior);
		release(&o, now);
		zassert_true(o.pending);
		zassert_equal(o.state, QUIESCING);
		zassert_equal(submit(&o, now, now + 8), -EBUSY);
		zassert_false(o.feedback_valid);
		prior = now;
	}
	zassert_equal(o.releases, 3u);
	zassert_true(o.expiry_observed);
	zassert_true(prior >= o.deadline);
	zassert_false(complete(&o, (struct completion){o.token + 1u, EXPIRED}, prior));
	zassert_true(o.pending);
	printk("SWE2 lifecycle experiment: three timer releases, elapsed simulated ms=%lld\n",
	       (long long)(prior - start));
	k_sem_give(&provider_gate);
	/* Only the test harness joins; the owner continues periodic release. */
	zassert_equal(k_thread_join(tid, K_SECONDS(1)), 0);
	struct completion done;
	zassert_equal(k_msgq_peek(&lifecycle_completions, &done), 0);
	zassert_equal(done.status, EXPIRED);
	release(&o, k_uptime_get());
	zassert_equal(o.state, STOPPED);
	zassert_false(o.pending);
	zassert_false(o.feedback_valid);
	k_timer_stop(&owner_timer);
}

ZTEST(zarc_lifecycle, test_quiesce_timeout_keeps_ownership)
{
	struct owner o = {.state = READY, .token = 7u, .pending = true, .deadline = 8};
	k_msgq_purge(&lifecycle_completions);
	zassert_true(quiesce(&o, 0, 20));
	release(&o, 20);
	zassert_equal(o.state, FAILED);
	zassert_true(o.pending);
	zassert_true(o.expiry_observed);
	zassert_equal(submit(&o, 21, 29), -EBUSY);
	/* Late acknowledgement can resolve ownership but must not repair readiness. */
	zassert_true(complete(&o, (struct completion){7u, EXPIRED}, 21));
	release(&o, 21);
	zassert_equal(o.state, FAILED);
	zassert_false(o.pending);
	zassert_false(o.feedback_valid);
}

ZTEST_SUITE(zarc_lifecycle, NULL, NULL, NULL, NULL, NULL);
