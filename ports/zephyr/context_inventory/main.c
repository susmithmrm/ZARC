// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
#include <string.h>
#include <zephyr/kernel.h>
#include <zephyr/sys/printk.h>
#include <zephyr/ztest.h>

enum { CAPACITY = 24, NAME_SIZE = 24, WORKER_PRIORITY = 5 };
K_THREAD_STACK_DEFINE(worker_stack, 2048);
K_SEM_DEFINE(started, 0, 1);
K_SEM_DEFINE(release, 0, 1);
static struct k_thread worker_context;
static int worker_wait;

struct row {
    char name[NAME_SIZE];
    char role;
    int priority;
};
struct snapshot {
    k_tid_t monitor;
    unsigned count;
    bool overflow;
    struct row rows[CAPACITY];
};
static struct snapshot snapshot;

static void collect(const struct k_thread *thread, void *data)
{
    struct snapshot *state = data;
    if (state->count == CAPACITY) {
        state->overflow = true;
        return;
    }
    struct row *row = &state->rows[state->count++];
    /* The kernel holds its thread-list lock: do not wait, allocate, or print. */
    k_tid_t id = (k_tid_t)thread;
    row->role = id == state->monitor ? 'M' : (id == &worker_context ? 'W' : 'U');
    row->priority = k_thread_priority_get(id);
    const char *name = k_thread_name_get(id);
    size_t i = 0;
    for (; name != NULL && i < NAME_SIZE - 1 && name[i] != '\0'; ++i) {
        char ch = name[i];
        row->name[i] = (ch >= 'a' && ch <= 'z') || (ch >= 'A' && ch <= 'Z') ||
                       (ch >= '0' && ch <= '9') || ch == '_' || ch == '.' || ch == '-' ? ch : '_';
    }
    row->name[i] = '\0';
}

static void inventory(const char *phase, bool worker_present)
{
    memset(&snapshot, 0, sizeof(snapshot));
    snapshot.monitor = k_current_get();
    k_thread_foreach(collect, &snapshot);
    zassert_false(snapshot.overflow, "thread snapshot capacity exhausted");
    unsigned monitor_count = 0, worker_count = 0;
    for (unsigned i = 0; i < snapshot.count; ++i) {
        const struct row *row = &snapshot.rows[i];
        if (row->role == 'M') {
            ++monitor_count;
            zassert_equal(strcmp(row->name, "zarc_monitor"), 0);
        } else if (row->role == 'W') {
            ++worker_count;
            zassert_equal(strcmp(row->name, "zarc_worker"), 0);
            zassert_equal(row->priority, WORKER_PRIORITY);
        }
        printk("ZARC_CTX_ROW %s %c %d %s\n", phase, row->role, row->priority,
               row->name[0] != '\0' ? row->name : "-");
    }
    zassert_equal(monitor_count, 1);
    zassert_equal(worker_count, worker_present ? 1 : 0);
    printk("ZARC_CTX_TOTAL %s %u\n", phase, snapshot.count);
}

static void worker(void *a, void *b, void *c)
{
    ARG_UNUSED(a);
    ARG_UNUSED(b);
    ARG_UNUSED(c);
    k_sem_give(&started);
    worker_wait = k_sem_take(&release, K_SECONDS(5));
}

ZTEST(zarc_context_inventory, test_thread_inventory_lifecycle)
{
    zassert_equal(k_thread_name_set(k_current_get(), "zarc_monitor"), 0);
    inventory("before", false);
    k_tid_t id = k_thread_create(&worker_context, worker_stack,
        K_THREAD_STACK_SIZEOF(worker_stack), worker, NULL, NULL, NULL,
        WORKER_PRIORITY, 0, K_FOREVER);
    zassert_equal_ptr(id, &worker_context);
    zassert_equal(k_thread_name_set(id, "zarc_worker"), 0);
    k_thread_start(id);
    zassert_equal(k_sem_take(&started, K_SECONDS(5)), 0);
    inventory("active", true);
    k_sem_give(&release);
    zassert_equal(k_thread_join(id, K_SECONDS(5)), 0);
    zassert_equal(worker_wait, 0);
    inventory("after", false);
    printk("ZARC_CTX_STACK worker %u\n", (unsigned)K_THREAD_STACK_SIZEOF(worker_stack));
}

ZTEST_SUITE(zarc_context_inventory, NULL, NULL, NULL, NULL, NULL);
