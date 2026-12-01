/* SPDX-License-Identifier: MIT
 * SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
 */
#ifndef ZARC_SDK_EXAMPLE_SERVICE_H
#define ZARC_SDK_EXAMPLE_SERVICE_H

#include "zarc/composition.h"
#include "zarc/sensor.h"

/* Candidate application-local example contract, not a released ABI.
 * Caller owns context, lifetime, monotonic timing and allocation.
 * Provider callback must be bounded and non-reentrant. This example has
 * no asynchronous work, retained value, physical authority or shared lock. */
typedef bool (*sdk_provider_read_fn)(void *, int32_t *);
typedef struct {
    sdk_provider_read_fn read;
    void *provider;
    bool initialized;
    bool ready;
} sdk_service;

typedef struct {
    zarc_sample_quality quality;
    int32_t value;
} sdk_observation;

/* Zero-initialize context flags before configuration. */
zarc_service_descriptor sdk_service_descriptor(sdk_service *, uint32_t id, bool required);
bool sdk_service_read(const zarc_composition *, uint32_t id, const sdk_service *, sdk_observation *);

typedef struct {
    int32_t value;
    bool available;
} sdk_virtual_provider;

/* Simulated provider only. Does not access a physical device. */
bool sdk_virtual_read(void *, int32_t *);

#endif
