/* SPDX-License-Identifier: MIT
 * Copyright (c) 2026 Susmith Manalil Radhakrishnan
 * SWE.2 isolated native simulator experiment. Not product software or WCET.
 */
#include <zephyr/kernel.h>
#include <zephyr/ztest.h>
#include <stdint.h>
#include <stdbool.h>
#include <errno.h>

enum operation { APPLY, SAMPLE };
struct request {
	enum operation kind;
	uint64_t epoch;
	uint64_t token;
	uint64_t deadline;
	bool desired;
};
struct response {
	uint64_t epoch;
	uint64_t token;
	enum operation kind;
	bool valid;
	bool applied;
	bool value;
};

K_MSGQ_DEFINE(probe_requests, sizeof(struct request), 1, 8);
K_MSGQ_DEFINE(probe_responses, sizeof(struct response), 1, 8);
K_SEM_DEFINE(probe_allow, 0, 1);
K_THREAD_STACK_DEFINE(probe_stack, 2048);
static struct k_thread probe_thread;
static unsigned int provider_request_limit;

/* Only the provider owns its benign virtual device. The test can deliberately
 * delay it. No physical device, network, or real product policy is involved.
 */
static void provider(void *a, void *b, void *c)
{
	ARG_UNUSED(a);
	ARG_UNUSED(b);
	ARG_UNUSED(c);
	bool value = false;
	for (unsigned int i = 0; i < provider_request_limit; ++i) {
		struct request r;
		if (k_sem_take(&probe_allow, K_FOREVER) != 0 ||
		    k_msgq_get(&probe_requests, &r, K_NO_WAIT) != 0) {
			return;
		}
		bool valid = (uint64_t)k_uptime_get() < r.deadline;
		bool applied = false;
		if (r.kind == APPLY && valid) {
			value = r.desired;
			applied = true;
		}
		struct response out = {
			.epoch = r.epoch,
			.token = r.token,
			.kind = r.kind,
			.valid = valid,
			.applied = applied,
			.value = value,
		};
		if (k_msgq_put(&probe_responses, &out, K_NO_WAIT) != 0) {
			return;
		}
	}
}

struct owner {
	uint64_t epoch;
	uint64_t token;
	bool outstanding;
	enum operation expected_kind;
	bool feedback_valid;
	bool observed;
	unsigned int releases;
};

static int submit(struct owner *o, enum operation kind, bool desired, uint64_t deadline)
{
	if (o->outstanding) {
		return -EBUSY;
	}
	if (o->token == UINT64_MAX) {
		return -EOVERFLOW;
	}
	if (deadline <= (uint64_t)k_uptime_get()) {
		return -ETIME;
	}
	struct request r = {kind, o->epoch, o->token + 1u, deadline, desired};
	int rc = k_msgq_put(&probe_requests, &r, K_NO_WAIT);
	if (rc == 0) {
		o->token = r.token;
		o->outstanding = true;
		o->expected_kind = kind;
	}
	return rc;
}

static bool accept(struct owner *o, const struct response *r)
{
	if (!o->outstanding || r->epoch != o->epoch ||
	    r->token != o->token || r->kind != o->expected_kind) {
		return false;
	}
	/* A correlated provider response settles ownership even if it reports an
	 * expired operation. Expiry alone, without this response, does not.
	 */
	o->outstanding = false;
	/* An effect acknowledgement is not observed feedback. */
	if (r->kind == SAMPLE && r->valid) {
		o->observed = r->value;
		o->feedback_valid = true;
	}
	return true;
}

static int owner_quiesce(const struct owner *o)
{
	return o->outstanding ? -EBUSY : 0;
}

static void owner_release(struct owner *o)
{
	struct response r;
	++o->releases;
	if (k_msgq_get(&probe_responses, &r, K_NO_WAIT) == 0) {
		(void)accept(o, &r);
	}
}

static k_tid_t start_provider(unsigned int request_limit)
{
	provider_request_limit = request_limit;
	return k_thread_create(&probe_thread, probe_stack,
		K_THREAD_STACK_SIZEOF(probe_stack), provider, NULL, NULL, NULL,
		K_PRIO_PREEMPT(5), 0, K_NO_WAIT);
}

ZTEST(zarc_architecture, test_delayed_provider_and_independent_feedback)
{
	struct owner o = {.epoch = 1u};
	k_msgq_purge(&probe_requests);
	k_msgq_purge(&probe_responses);
	k_sem_reset(&probe_allow);
	k_tid_t tid = start_provider(2u);
	zassert_not_null(tid);
	uint64_t deadline = (uint64_t)k_uptime_get() + 1000U;
	zassert_equal(submit(&o, APPLY, true, deadline), 0);
	/* The provider cannot complete until the test releases its gate.
	 * Exercise three independent local releases, not a timing measurement.
	 */
	for (unsigned int i = 0; i < 3; ++i) {
		owner_release(&o);
		zassert_true(o.outstanding);
		zassert_false(o.feedback_valid);
		zassert_equal(owner_quiesce(&o), -EBUSY);
		zassert_equal(submit(&o, APPLY, false, deadline), -EBUSY);
	}
	zassert_equal(o.releases, 3u);
	struct request excess = {APPLY, 1u, 99u, deadline, false};
	zassert_not_equal(k_msgq_put(&probe_requests, &excess, K_NO_WAIT), 0);
	struct response stale = {2u, o.token, APPLY, true, true, true};
	zassert_false(accept(&o, &stale));
	struct response wrong_kind = {o.epoch, o.token, SAMPLE, true, false, true};
	zassert_false(accept(&o, &wrong_kind));
	zassert_true(o.outstanding);
	k_sem_give(&probe_allow);
	/* Only the test harness waits, never the owner path. */
	struct response ack;
	zassert_equal(k_msgq_get(&probe_responses, &ack, K_SECONDS(1)), 0);
	zassert_equal(ack.kind, APPLY);
	zassert_true(ack.valid);
	zassert_true(ack.applied);
	zassert_true(accept(&o, &ack));
	zassert_false(o.feedback_valid);
	zassert_equal(owner_quiesce(&o), 0);
	zassert_equal(submit(&o, SAMPLE, false, deadline), 0);
	k_sem_give(&probe_allow);
	struct response sample;
	zassert_equal(k_msgq_get(&probe_responses, &sample, K_SECONDS(1)), 0);
	zassert_equal(sample.kind, SAMPLE);
	zassert_true(sample.valid);
	zassert_true(accept(&o, &sample));
	zassert_true(o.feedback_valid);
	zassert_true(o.observed);
	zassert_false(accept(&o, &sample));
	zassert_equal(k_thread_join(tid, K_SECONDS(1)), 0);
}

ZTEST(zarc_architecture, test_deadline_does_not_release_owned_effect)
{
	struct owner o = {.epoch = 3u};
	k_msgq_purge(&probe_requests);
	k_msgq_purge(&probe_responses);
	k_sem_reset(&probe_allow);
	k_tid_t tid = start_provider(1u);
	zassert_not_null(tid);
	uint64_t deadline = (uint64_t)k_uptime_get() + 5U;
	zassert_equal(submit(&o, APPLY, true, deadline), 0);

	/* Keep the provider gated until the accepted request's deadline passes.
	 * The owner does not clear or reuse the effect identity on elapsed time.
	 */
	k_sleep(K_MSEC(20));
	owner_release(&o);
	zassert_true(o.outstanding);
	zassert_equal(o.token, 1u);
	zassert_equal(owner_quiesce(&o), -EBUSY);
	zassert_equal(submit(&o, SAMPLE, false,
		(uint64_t)k_uptime_get() + 1000U), -EBUSY);
	zassert_false(o.feedback_valid);

	k_sem_give(&probe_allow);
	struct response expired;
	zassert_equal(k_msgq_get(&probe_responses, &expired, K_SECONDS(1)), 0);
	zassert_equal(expired.kind, APPLY);
	zassert_false(expired.valid);
	zassert_false(expired.applied);
	zassert_true(o.outstanding);
	zassert_true(accept(&o, &expired));
	zassert_false(o.outstanding);
	zassert_equal(owner_quiesce(&o), 0);
	zassert_false(o.feedback_valid);
	zassert_equal(k_thread_join(tid, K_SECONDS(1)), 0);
}

ZTEST(zarc_architecture, test_full_queue_and_exhausted_identity)
{
	struct owner o = {.epoch = 2u};
	uint64_t deadline = (uint64_t)k_uptime_get() + 1000U;
	struct request occupied = {SAMPLE, 2u, 99u, deadline, false};
	k_msgq_purge(&probe_requests);
	zassert_equal(k_msgq_put(&probe_requests, &occupied, K_NO_WAIT), 0);
	zassert_not_equal(submit(&o, APPLY, true, deadline), 0);
	zassert_false(o.outstanding);
	zassert_equal(o.token, 0u);
	k_msgq_purge(&probe_requests);
	o.token = UINT64_MAX;
	zassert_equal(submit(&o, SAMPLE, false, deadline), -EOVERFLOW);
	zassert_false(o.outstanding);
	/* Exhaustion takes precedence if both rejection conditions hold. */
	zassert_equal(submit(&o, SAMPLE, false, (uint64_t)k_uptime_get()), -EOVERFLOW);
	zassert_false(o.outstanding);
	zassert_equal(o.token, UINT64_MAX);

	/* Isolate expiry with a fresh identity; no request may be queued. */
	struct owner fresh = {.epoch = 4u};
	zassert_equal(submit(&fresh, SAMPLE, false, (uint64_t)k_uptime_get()), -ETIME);
	zassert_false(fresh.outstanding);
	zassert_equal(fresh.token, 0u);
	zassert_equal(k_msgq_num_used_get(&probe_requests), 0u);
}

ZTEST_SUITE(zarc_architecture, NULL, NULL, NULL, NULL, NULL);
