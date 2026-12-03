/* SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors */
/* SPDX-License-Identifier: MIT */
#ifndef ZARC_HOSTED_FREERTOS_CONFIG
#define ZARC_HOSTED_FREERTOS_CONFIG
#include <stdlib.h>

#define configUSE_PREEMPTION                    1
#define configUSE_IDLE_HOOK                     0
#define configUSE_TICK_HOOK                     0
#define configTICK_RATE_HZ                      100u
#define configMAX_PRIORITIES                    4
#define configMINIMAL_STACK_SIZE                4096
#define configMAX_TASK_NAME_LEN                 16
#define configUSE_16_BIT_TICKS                  0
#define configIDLE_SHOULD_YIELD                 1
#define configUSE_MUTEXES                       0
#define configUSE_TIMERS                        0
/* The upstream static-memory helper defines a timer buffer even with timers disabled. */
#define configTIMER_TASK_STACK_DEPTH            configMINIMAL_STACK_SIZE
#define configSUPPORT_STATIC_ALLOCATION         1
#define configSUPPORT_DYNAMIC_ALLOCATION        0
#define configKERNEL_PROVIDED_STATIC_MEMORY     1
#define INCLUDE_vTaskDelay                      1
#define INCLUDE_vTaskDelete                     1
#define configASSERT(ok) do { if (!(ok)) abort(); } while (0)
#endif
