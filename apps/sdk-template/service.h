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

/* CON-028 isolated two-member group. One serialized owner; no thread-safety
 * claim. Membership 0/1 is fixed for this benign fixture. Epoch and generation
 * must be nonzero and monotonically increase; no implicit wrap or reset. */
#define SDK_GROUP_MEMBERS 2u
typedef struct {
    uint64_t epoch, generation;
    unsigned seen, valid;
    bool conflicted;
    int32_t values[SDK_GROUP_MEMBERS];
} sdk_group;
typedef struct {
    uint64_t epoch, generation;
    int32_t values[SDK_GROUP_MEMBERS];
} sdk_group_snapshot;
/* Zero-initialize before the first begin. Begin only for a newer epoch. */
bool sdk_group_begin(sdk_group *, uint64_t epoch);
/* Reject old/foreign epochs or generations, invalid members and duplicates.
 * A duplicate invalidates the current generation. Non-valid quality records
 * a missing usable member, never a valid value. New generation clears group. */
bool sdk_group_offer(sdk_group *, uint64_t epoch, uint64_t generation,
                     unsigned member, sdk_observation observation);
/* On failure clear the output, including any previously published snapshot. */
bool sdk_group_read(const sdk_group *, sdk_group_snapshot *);

#endif
