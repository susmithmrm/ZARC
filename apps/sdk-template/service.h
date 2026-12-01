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

/* Synthetic observation policies only; not a diagnostic manager, network
 * controller, synchronized clock, or permission to operate a function.
 * All contexts have one serialized owner and are zero-initialized. */
typedef enum {
    SDK_EVENT_UNKNOWN, SDK_EVENT_PENDING, SDK_EVENT_CLEAR, SDK_EVENT_QUALIFIED
} sdk_event_state;
typedef struct {
    uint64_t epoch, sequence, tick;
    bool enabled, storage_enabled, required_evidence;
    zarc_sample_quality quality;
    sdk_event_state state;
    unsigned consecutive_faults;
    uint32_t recorded_faults;
} sdk_event;
bool sdk_event_begin(sdk_event *, uint64_t epoch, bool required_evidence);
bool sdk_event_policy(sdk_event *, bool enabled, bool storage_enabled);
bool sdk_event_observe(sdk_event *, uint64_t epoch, uint64_t sequence,
                       uint64_t tick, zarc_sample_quality quality, bool fault);
typedef enum {
    SDK_AVAIL_UNKNOWN, SDK_AVAIL_AVAILABLE, SDK_AVAIL_INHIBITED
} sdk_availability;
/* Fixed two-event synthetic matrix; only masked observations are relevant.
 * AVAILABLE is observation quality, never actual permission or authority. */
sdk_availability sdk_event_availability(const sdk_event events[2], unsigned mask,
                                        uint64_t now, uint64_t max_age);

typedef enum {
    SDK_NET_UNKNOWN, SDK_NET_AWAKE, SDK_NET_ASLEEP, SDK_NET_UNAVAILABLE
} sdk_network_mode;
typedef struct {
    uint64_t epoch, sequence;
    sdk_network_mode mode;
    unsigned wake_reasons;
    uint32_t wake_count[2];
} sdk_network_observation;
bool sdk_network_begin(sdk_network_observation *, uint64_t epoch);
/* Reports observed mode. Wake bits 0/1 are synthetic; new events may carry
 * both bits. Duplicate/old sequence is rejected; unavailable clears reasons. */
bool sdk_network_report(sdk_network_observation *, uint64_t epoch, uint64_t sequence,
                        sdk_network_mode mode, unsigned reasons);

typedef struct {
    uint64_t epoch, sequence, local_tick, reported_tick, uncertainty;
    bool synchronized;
} sdk_time_observation;
bool sdk_time_begin(sdk_time_observation *, uint64_t epoch);
bool sdk_time_report(sdk_time_observation *, uint64_t epoch, uint64_t sequence,
                     uint64_t local_tick, bool synchronized,
                     uint64_t reported_tick, uint64_t uncertainty);
/* Return the recorded remote observation, not an extrapolated current clock.
 * Local monotonic age is separate from the remote reported timestamp. */
bool sdk_time_read(const sdk_time_observation *, uint64_t now, uint64_t max_age,
                   uint64_t max_uncertainty, uint64_t *reported_tick, uint64_t *uncertainty);

#endif
