// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
/* Actual Zephyr kernel queue and separate producer/consumer contexts.
 * Synthetic observations only; no physical output or host transport. */
#include <zephyr/kernel.h>
#include <zephyr/sys/printk.h>
#include <zephyr/ztest.h>
#include <errno.h>
#include "reference_scenario.h"

enum { STEPS=5, CAPACITY=2, PHASES=4 };
struct observation {
    uint32_t generation;
    uint32_t epoch;
    uint32_t demand;
    uint32_t fault;
    int32_t temperature;
};
K_MSGQ_DEFINE(observations, sizeof(struct observation), CAPACITY, 4);
K_THREAD_STACK_DEFINE(producer_stack, 2048);
static struct k_thread producer;
static zarc_thermal state;
static struct observation produced[STEPS];
static int put_results[STEPS];
static uint32_t phase;

static void produce(void *a, void *b, void *c)
{
    ARG_UNUSED(a); ARG_UNUSED(b); ARG_UNUSED(c);
    for (unsigned i=0; i<STEPS; ++i) {
        const uint32_t generation=phase*STEPS+i;
        const uint64_t now=(uint64_t)generation*10u;
        zarc_temperature sample=zarc_reference_input(ZARC_REFERENCE_NOMINAL,i);
        sample.sequence=generation;
        sample.measured_ms=now;
        const zarc_thermal_result result=zarc_thermal_step(&state,&sample,now);
        produced[i]=(struct observation){generation,phase+1u,
            result.simulated_demand_permille,(uint32_t)result.fault,sample.temperature_mc};
        /* Never wait for the consumer, even when the queue is full. */
        put_results[i]=k_msgq_put(&observations,&produced[i],K_NO_WAIT);
        k_sleep(K_MSEC(10));
    }
}

ZTEST(zarc_autonomy, test_consumer_absence_and_return)
{
    static const unsigned expected_demand[STEPS]={0,0,1000,1000,0};
    zassert_true(zarc_thermal_init(&state,(zarc_thermal_config){25000,40000,20}));
    for (phase=0; phase<PHASES; ++phase) {
        const bool online=(phase%2u)==1u;
        struct observation received[STEPS];
        unsigned count=0u,admitted=0u,dropped=0u,purged=0u;
        zassert_equal(k_msgq_num_used_get(&observations),0u);
        k_tid_t tid=k_thread_create(&producer,producer_stack,
            K_THREAD_STACK_SIZEOF(producer_stack),produce,NULL,NULL,NULL,5,0,K_NO_WAIT);
        /* The test context is the consumer, not a dependency of the producer. */
        if (online) {
            for (unsigned i=0;i<STEPS;++i) {
                zassert_equal(k_msgq_get(&observations,&received[i],K_MSEC(500)),0);
                ++count;
            }
        }
        zassert_equal(k_thread_join(tid,K_SECONDS(2)),0);
        for (unsigned i=0;i<STEPS;++i) {
            const struct observation *p=&produced[i];
            zassert_equal(p->generation,phase*STEPS+i);
            zassert_equal(p->epoch,phase+1u);
            zassert_equal(p->demand,expected_demand[i]);
            zassert_equal(p->fault,0u);
            if (put_results[i]==0) { ++admitted; }
            else { zassert_equal(put_results[i],-ENOMSG); ++dropped; }
            if (online) {
                const struct observation *q=&received[i];
                zassert_equal(q->generation,p->generation);
                zassert_equal(q->epoch,p->epoch);
                zassert_equal(q->temperature,p->temperature);
                zassert_equal(q->demand,p->demand);
                zassert_equal(q->fault,p->fault);
            }
            printk("ZARC_AUTONOMY_FRAME %u %u %u %d %u %u\n",
                phase,p->generation,p->epoch,(int)p->temperature,p->demand,p->fault);
        }
        if (online) {
            zassert_equal(admitted,STEPS);
            zassert_equal(dropped,0u);
            zassert_equal(count,STEPS);
            zassert_equal(k_msgq_num_used_get(&observations),0u);
        } else {
            zassert_equal(admitted,CAPACITY);
            zassert_equal(dropped,STEPS-CAPACITY);
            zassert_equal(k_msgq_num_used_get(&observations),CAPACITY);
            purged=k_msgq_num_used_get(&observations);
            /* Never deliver queued history as current on a later connection. */
            k_msgq_purge(&observations);
        }
        zassert_equal(STEPS,admitted+dropped);
        zassert_equal(admitted,count+purged);
        printk("ZARC_AUTONOMY_PHASE %u %u %u %u %u %u\n",
            phase,(unsigned)online,admitted,dropped,count,purged);
    }
    printk("ZARC_AUTONOMY_COMPLETE\n");
}
ZTEST_SUITE(zarc_autonomy,NULL,NULL,NULL,NULL,NULL);
