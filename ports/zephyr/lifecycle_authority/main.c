// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
#include <errno.h>
#include <zephyr/kernel.h>
#include <zephyr/sys/printk.h>
#include <zephyr/ztest.h>

enum domain { VEHICLE_MODEL, RESOURCE_MODEL, VM_MODEL, SERVICE, DOMAIN_COUNT };
enum state {
    VEHICLE_PARKED, VEHICLE_READY,
    RESOURCE_FREE, RESOURCE_RESERVED,
    VM_STOPPED, VM_RUNNING,
    SERVICE_DISABLED, SERVICE_AVAILABLE
};

static const enum state inactive[DOMAIN_COUNT] = {
    VEHICLE_PARKED, RESOURCE_FREE, VM_STOPPED, SERVICE_DISABLED
};
static const enum state active[DOMAIN_COUNT] = {
    VEHICLE_READY, RESOURCE_RESERVED, VM_RUNNING, SERVICE_AVAILABLE
};
static enum state phases[DOMAIN_COUNT];
static struct k_thread actors[DOMAIN_COUNT];
K_THREAD_STACK_ARRAY_DEFINE(stacks, DOMAIN_COUNT, 2048);
K_SEM_DEFINE(vehicle_in, 0, 1);
K_SEM_DEFINE(resource_in, 0, 1);
K_SEM_DEFINE(vm_in, 0, 1);
K_SEM_DEFINE(service_in, 0, 1);
K_SEM_DEFINE(reply, 0, 1);
static struct k_sem *const inboxes[DOMAIN_COUNT] = {
    &vehicle_in, &resource_in, &vm_in, &service_in
};

static struct {
    enum domain domain;
    enum state requested;
    bool stop;
    int result;
} operation;

/* Single staged request at a time: no callers supply their own authority.
 * This only changes model state, never a device, process or VM. */
static int apply(enum domain domain, enum state requested)
{
    if ((unsigned)domain >= DOMAIN_COUNT) {
        return -EINVAL;
    }
    if (k_current_get() != &actors[domain]) {
        return -EPERM;
    }
    if (requested != inactive[domain] && requested != active[domain]) {
        return -EINVAL;
    }
    if (requested == phases[domain]) {
        return -EALREADY;
    }
    phases[domain] = requested;
    return 0;
}

static void actor(void *a, void *b, void *c)
{
    ARG_UNUSED(b);
    ARG_UNUSED(c);
    struct k_sem *inbox = a;
    for (;;) {
        if (k_sem_take(inbox, K_SECONDS(5)) != 0) {
            return;
        }
        if (operation.stop) {
            k_sem_give(&reply);
            return;
        }
        operation.result = apply(operation.domain, operation.requested);
        k_sem_give(&reply);
    }
}

static int request(enum domain owner, enum domain domain, enum state requested)
{
    operation.domain = domain;
    operation.requested = requested;
    k_sem_give(inboxes[owner]);
    const int rc = k_sem_take(&reply, K_MSEC(500));
    return rc == 0 ? operation.result : rc;
}

static void check_phases(const enum state expected[DOMAIN_COUNT])
{
    for (unsigned i = 0; i < DOMAIN_COUNT; ++i) {
        zassert_equal(phases[i], expected[i]);
    }
}

ZTEST(zarc_lifecycle_authority, test_independent_lifecycle_owners)
{
    enum state expected[DOMAIN_COUNT];
    unsigned allowed = 0, refused = 0;
    for (unsigned i = 0; i < DOMAIN_COUNT; ++i) {
        phases[i] = inactive[i];
        expected[i] = inactive[i];
        (void)k_thread_create(&actors[i], stacks[i], K_THREAD_STACK_SIZEOF(stacks[i]),
                              actor, inboxes[i], NULL, NULL, 5, 0, K_NO_WAIT);
    }
    for (unsigned domain = 0; domain < DOMAIN_COUNT; ++domain) {
        for (unsigned owner = 0; owner < DOMAIN_COUNT; ++owner) {
            const int rc = request(owner, domain, active[domain]);
            if (owner == domain) {
                zassert_equal(rc, 0);
                expected[domain] = active[domain];
                ++allowed;
            } else {
                zassert_equal(rc, -EPERM);
                ++refused;
            }
            check_phases(expected);
        }
    }

    /* Even the assigned owner cannot insert another domain's state. */
    zassert_equal(request(VM_MODEL, VM_MODEL, RESOURCE_RESERVED), -EINVAL);
    zassert_equal(request(VM_MODEL, VM_MODEL, VM_RUNNING), -EALREADY);
    check_phases(expected);

    zassert_equal(request(VM_MODEL, VM_MODEL, VM_STOPPED), 0);
    expected[VM_MODEL] = VM_STOPPED;
    check_phases(expected);
    zassert_equal(request(VM_MODEL, VM_MODEL, VM_RUNNING), 0);
    expected[VM_MODEL] = VM_RUNNING;
    check_phases(expected);

    /* Each actor acknowledges shutdown before the next request is staged. */
    operation.stop = true;
    for (unsigned i = 0; i < DOMAIN_COUNT; ++i) {
        k_sem_give(inboxes[i]);
        zassert_equal(k_sem_take(&reply, K_MSEC(500)), 0);
        zassert_equal(k_thread_join(&actors[i], K_MSEC(500)), 0);
    }
    printk("ZARC_AUTHORITY_OK domains=%u owner_admitted=%u cross_refused=%u vm_cycle=1 untouched=3\n",
           (unsigned)DOMAIN_COUNT, allowed, refused);
}

ZTEST_SUITE(zarc_lifecycle_authority, NULL, NULL, NULL, NULL, NULL);
