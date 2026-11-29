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
	bool desired;
};
struct response {
	uint64_t epoch;
	uint64_t token;
	enum operation kind;
	bool value;
};

K_MSGQ_DEFINE(probe_requests, sizeof(struct request), 1, 8);
K_MSGQ_DEFINE(probe_responses, sizeof(struct response), 1, 8);
K_SEM_DEFINE(probe_allow, 0, 1);
K_THREAD_STACK_DEFINE(probe_stack, 2048);
static struct k_thread probe_thread;

/* Only the provider owns its benign virtual device. The test can deliberately
 * delay it. No physical device, network, or real product policy is involved.
 */
static void provider(void *a, void *b, void *c)
{
	ARG_UNUSED(a);
	ARG_UNUSED(b);
	ARG_UNUSED(c);
	bool value = false;
	for (unsigned int i = 0; i < 2; ++i) {
		struct request r;
		if (k_sem_take(&probe_allow, K_FOREVER) != 0 ||
		    k_msgq_get(&probe_requests, &r, K_NO_WAIT) != 0) {
			return;
		}
		if (r.kind == APPLY) {
			value = r.desired;
		}
		struct response out = {r.epoch, r.token, r.kind, value};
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

static int submit(struct owner *o, enum operation kind, bool desired)
{
	if (o->outstanding) {
		return -EBUSY;
	}
	if (o->token == UINT64_MAX) {
		return -EOVERFLOW;
	}
	struct request r = {kind, o->epoch, o->token + 1u, desired};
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
	o->outstanding = false;
	/* An effect acknowledgement is not observed feedback. */
	if (r->kind == SAMPLE) {
		o->observed = r->value;
		o->feedback_valid = true;
	}
	return true;
}

static void owner_release(struct owner *o)
{
	struct response r;
	++o->releases;
	if (k_msgq_get(&probe_responses, &r, K_NO_WAIT) == 0) {
		(void)accept(o, &r);
	}
}

ZTEST(zarc_architecture, test_delayed_provider_and_independent_feedback)
{
	struct owner o = {.epoch = 1u};
	k_msgq_purge(&probe_requests);
	k_msgq_purge(&probe_responses);
	k_sem_reset(&probe_allow);
	k_tid_t tid = k_thread_create(&probe_thread, probe_stack,
		K_THREAD_STACK_SIZEOF(probe_stack), provider, NULL, NULL, NULL,
		K_PRIO_PREEMPT(5), 0, K_NO_WAIT);
	zassert_not_null(tid);
	zassert_equal(submit(&o, APPLY, true), 0);
	/* The provider cannot complete until the test releases its gate.
	 * Exercise three independent local releases, not a timing measurement.
	 */
	for (unsigned int i = 0; i < 3; ++i) {
		owner_release(&o);
		zassert_true(o.outstanding);
		zassert_false(o.feedback_valid);
		zassert_equal(submit(&o, APPLY, false), -EBUSY);
	}
	zassert_equal(o.releases, 3u);
	struct request excess = {APPLY, 1u, 99u, false};
	zassert_not_equal(k_msgq_put(&probe_requests, &excess, K_NO_WAIT), 0);
	struct response stale = {2u, o.token, APPLY, true};
	zassert_false(accept(&o, &stale));
	struct response wrong_kind = {o.epoch, o.token, SAMPLE, true};
	zassert_false(accept(&o, &wrong_kind));
	zassert_true(o.outstanding);
	k_sem_give(&probe_allow);
	/* Only the test harness waits, never the owner path. */
	struct response ack;
	zassert_equal(k_msgq_get(&probe_responses, &ack, K_SECONDS(1)), 0);
	zassert_equal(ack.kind, APPLY);
	zassert_true(accept(&o, &ack));
	zassert_false(o.feedback_valid);
	zassert_equal(submit(&o, SAMPLE, false), 0);
	k_sem_give(&probe_allow);
	struct response sample;
	zassert_equal(k_msgq_get(&probe_responses, &sample, K_SECONDS(1)), 0);
	zassert_equal(sample.kind, SAMPLE);
	zassert_true(accept(&o, &sample));
	zassert_true(o.feedback_valid);
	zassert_true(o.observed);
	zassert_false(accept(&o, &sample));
	zassert_equal(k_thread_join(tid, K_SECONDS(1)), 0);
}

ZTEST(zarc_architecture, test_full_queue_and_exhausted_identity)
{
	struct owner o = {.epoch = 2u};
	struct request occupied = {SAMPLE, 2u, 99u, false};
	k_msgq_purge(&probe_requests);
	zassert_equal(k_msgq_put(&probe_requests, &occupied, K_NO_WAIT), 0);
	zassert_not_equal(submit(&o, APPLY, true), 0);
	zassert_false(o.outstanding);
	zassert_equal(o.token, 0u);
	k_msgq_purge(&probe_requests);
	o.token = UINT64_MAX;
	zassert_equal(submit(&o, SAMPLE, false), -EOVERFLOW);
	zassert_false(o.outstanding);
}

ZTEST_SUITE(zarc_architecture, NULL, NULL, NULL, NULL, NULL);
