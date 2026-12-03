/* SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors */
/* SPDX-License-Identifier: MIT */
#include "FreeRTOS.h"
#include "task.h"
#include "reference_scenario.h"
#include <stdatomic.h>
#include <stdio.h>
#include <stdlib.h>

enum { OWNER_STACK_WORDS = 4096 };
static StaticTask_t owner_control;
static StackType_t owner_stack[OWNER_STACK_WORDS];
static atomic_int result = ATOMIC_VAR_INIT(EXIT_FAILURE);

static void owner(void *context)
{
    (void)context;
    for (unsigned s = 0; s < ZARC_REFERENCE_SCENARIOS; s++) {
        const zarc_reference_scenario scenario = (zarc_reference_scenario)s;
        zarc_thermal state;
        configASSERT(zarc_thermal_init(&state, (zarc_thermal_config){25000, 40000, 20}));
        for (size_t i = 0; i < ZARC_REFERENCE_STEPS; i++) {
            zarc_temperature sample = zarc_reference_input(scenario, i);
            const unsigned now = (unsigned)i * 10u;
            zarc_thermal_result step = zarc_thermal_step(&state, &sample, now);
            configASSERT(printf("ZARC_FRAME %s {\"generation\":%u,\"now_ms\":%u,"
                   "\"sequence\":%u,\"measured_ms\":%u,\"temperature_mc\":%d,"
                   "\"input_quality\":%d,\"simulated_demand_permille\":%u,\"fault\":%d}\n",
                   zarc_reference_name(scenario), (unsigned)i, now, (unsigned)sample.sequence,
                   (unsigned)sample.measured_ms, (int)sample.temperature_mc, (int)sample.quality,
                   (unsigned)step.simulated_demand_permille, (int)step.fault) > 0);
            vTaskDelay(1);
        }
    }
    configASSERT(puts("ZARC_REPLAY_COMPLETE") >= 0);
    configASSERT(fflush(stdout) == 0);
    atomic_store(&result, EXIT_SUCCESS);
    vTaskEndScheduler();
    abort();
}

int main(void)
{
    configASSERT(xTaskCreateStatic(owner, "thermal-owner", OWNER_STACK_WORDS,
                                   NULL, 2, owner_stack, &owner_control) != NULL);
    vTaskStartScheduler();
    int status = atomic_load(&result);
    if (status == EXIT_SUCCESS) {
        printf("HOSTED_FREERTOS_COMPLETE stack_words=%d word_bytes=%zu task_control_bytes=%zu\n",
               OWNER_STACK_WORDS, sizeof(StackType_t), sizeof(StaticTask_t));
    }
    return status;
}
