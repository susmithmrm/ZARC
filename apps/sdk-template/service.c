/* SPDX-License-Identifier: MIT
 * SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
 * Benign SDK example. No device write, network, allocation or scheduler.
 */
#include "service.h"

static bool initialize(void *context)
{
    sdk_service *s = context;
    if (!s || !s->read || !s->provider || s->initialized) return false;
    s->initialized = true;
    s->ready = false;
    return true;
}

static bool start(void *context)
{
    sdk_service *s = context;
    if (!s || !s->initialized || s->ready) return false;
    s->ready = true;
    return true;
}

static bool quiesce(void *context, uint64_t deadline)
{
    sdk_service *s = context;
    if (!s || !s->initialized || !s->ready || !deadline) return false;
    /* Sole owner: there is no queued or outstanding work in this template.
     * The composition owner checks the deadline before invoking this callback. */
    s->ready = false;
    return true;
}

static bool suspend_service(void *context)
{
    sdk_service *s = context;
    return s && s->initialized && !s->ready;
}

static bool resume_service(void *context)
{
    return start(context);
}

static void release(void *context)
{
    sdk_service *s = context;
    if (s) {
        s->ready = false;
        s->initialized = false;
    }
}

zarc_service_descriptor sdk_service_descriptor(sdk_service *s, uint32_t id, bool required)
{
    return (zarc_service_descriptor){
        .id = id, .required = required, .context = s,
        .init = initialize, .start = start, .quiesce = quiesce,
        .suspend = suspend_service, .resume = resume_service, .release = release
    };
}

bool sdk_service_read(const zarc_composition *composition, uint32_t id,
                      const sdk_service *s, sdk_observation *out)
{
    if (!out) return false;
    *out = (sdk_observation){.quality = ZARC_SAMPLE_UNKNOWN};
    if (!composition || !s || !s->initialized || !s->ready || !s->read ||
        !zarc_composition_admits(composition, id)) return false;
    /* Confirm that the admitted descriptor actually belongs to this context. */
    bool bound = false;
    for (size_t i = 0; i < composition->count; ++i) {
        if (composition->services[i].id == id && composition->services[i].context == s &&
            composition->services[i].init == initialize) {
            bound = true;
            break;
        }
    }
    if (!bound) return false;
    int32_t value = 0;
    if (!s->read(s->provider, &value)) {
        out->quality = ZARC_SAMPLE_FAULT;
        return false;
    }
    out->value = value;
    out->quality = ZARC_SAMPLE_VALID;
    return true;
}

bool sdk_group_begin(sdk_group *group, uint64_t epoch)
{
    if (!group || !epoch || epoch <= group->epoch) return false;
    *group = (sdk_group){.epoch = epoch};
    return true;
}

bool sdk_group_offer(sdk_group *group, uint64_t epoch, uint64_t generation,
                     unsigned member, sdk_observation observation)
{
    if (!group || !group->epoch || epoch != group->epoch || !generation ||
        generation < group->generation || member >= SDK_GROUP_MEMBERS) return false;
    if (observation.quality != ZARC_SAMPLE_UNKNOWN &&
        observation.quality != ZARC_SAMPLE_VALID &&
        observation.quality != ZARC_SAMPLE_STALE &&
        observation.quality != ZARC_SAMPLE_FAULT) return false;
    if (generation > group->generation) {
        *group = (sdk_group){.epoch = epoch, .generation = generation};
    }
    const unsigned bit = 1u << member;
    if (group->seen & bit) {
        group->conflicted = true;
        return false;
    }
    group->seen |= bit;
    if (observation.quality == ZARC_SAMPLE_VALID) {
        group->valid |= bit;
        group->values[member] = observation.value;
    }
    return true;
}

bool sdk_group_read(const sdk_group *group, sdk_group_snapshot *out)
{
    if (!out) return false;
    *out = (sdk_group_snapshot){0};
    const unsigned all = (1u << SDK_GROUP_MEMBERS) - 1u;
    if (!group || !group->epoch || !group->generation || group->conflicted ||
        group->seen != all || group->valid != all) return false;
    out->epoch = group->epoch;
    out->generation = group->generation;
    for (unsigned i = 0; i < SDK_GROUP_MEMBERS; ++i) out->values[i] = group->values[i];
    return true;
}

static bool observation_quality(zarc_sample_quality quality)
{
    return quality == ZARC_SAMPLE_UNKNOWN || quality == ZARC_SAMPLE_VALID ||
           quality == ZARC_SAMPLE_STALE || quality == ZARC_SAMPLE_FAULT;
}

static uint32_t increment_saturating(uint32_t value)
{
    return value == UINT32_MAX ? value : value + 1u;
}

bool sdk_event_begin(sdk_event *event, uint64_t epoch, bool required_evidence)
{
    if (!event || !epoch || epoch <= event->epoch) return false;
    /* Preserve historical count across epoch change. It is not durable storage. */
    uint32_t recorded = event->recorded_faults;
    *event = (sdk_event){.epoch = epoch, .required_evidence = required_evidence,
                        .recorded_faults = recorded};
    return true;
}

bool sdk_event_policy(sdk_event *event, bool enabled, bool storage_enabled)
{
    if (!event || !event->epoch) return false;
    if (event->enabled != enabled) {
        event->state = SDK_EVENT_UNKNOWN;
        event->consecutive_faults = 0;
    }
    event->enabled = enabled;
    event->storage_enabled = storage_enabled;
    return true;
}

bool sdk_event_observe(sdk_event *event, uint64_t epoch, uint64_t sequence,
                       uint64_t tick, zarc_sample_quality quality, bool fault)
{
    if (!event || !event->epoch || epoch != event->epoch ||
        !sequence || sequence <= event->sequence || tick < event->tick ||
        !observation_quality(quality) || (quality != ZARC_SAMPLE_VALID && fault))
        return false;
    event->sequence = sequence;
    event->tick = tick;
    event->quality = quality;
    /* Mandatory evidence counts valid observed faults even when optional
     * qualification or recording is disabled. Counters do not clear on toggle. */
    if (quality == ZARC_SAMPLE_VALID && fault &&
        (event->required_evidence || (event->enabled && event->storage_enabled)))
        event->recorded_faults = increment_saturating(event->recorded_faults);
    if (!event->enabled || quality != ZARC_SAMPLE_VALID) {
        event->state = SDK_EVENT_UNKNOWN;
        event->consecutive_faults = 0;
    } else if (!fault) {
        event->state = SDK_EVENT_CLEAR;
        event->consecutive_faults = 0;
    } else {
        if (event->consecutive_faults < 2u) ++event->consecutive_faults;
        event->state = event->consecutive_faults == 2u ? SDK_EVENT_QUALIFIED : SDK_EVENT_PENDING;
    }
    return true;
}

sdk_availability sdk_event_availability(const sdk_event events[2], unsigned mask,
                                        uint64_t now, uint64_t max_age)
{
    if (!events || !mask || (mask & ~3u)) return SDK_AVAIL_UNKNOWN;
    bool unknown = false;
    for (unsigned i = 0; i < 2u; ++i) {
        if (!(mask & (1u << i))) continue;
        const sdk_event *event = &events[i];
        if (!event->epoch || !event->sequence || !event->enabled ||
            event->quality != ZARC_SAMPLE_VALID || now < event->tick ||
            now - event->tick > max_age) {
            unknown = true;
        } else if (event->state == SDK_EVENT_QUALIFIED) {
            return SDK_AVAIL_INHIBITED;
        } else if (event->state != SDK_EVENT_CLEAR) {
            unknown = true;
        }
    }
    return unknown ? SDK_AVAIL_UNKNOWN : SDK_AVAIL_AVAILABLE;
}

bool sdk_network_begin(sdk_network_observation *network, uint64_t epoch)
{
    if (!network || !epoch || epoch <= network->epoch) return false;
    *network = (sdk_network_observation){.epoch = epoch};
    return true;
}

bool sdk_network_report(sdk_network_observation *network, uint64_t epoch, uint64_t sequence,
                        sdk_network_mode mode, unsigned reasons)
{
    if (!network || !network->epoch || epoch != network->epoch ||
        !sequence || sequence <= network->sequence || (reasons & ~3u) ||
        (mode != SDK_NET_UNKNOWN && mode != SDK_NET_AWAKE &&
         mode != SDK_NET_ASLEEP && mode != SDK_NET_UNAVAILABLE) ||
        (reasons && mode != SDK_NET_AWAKE))
        return false;
    network->sequence = sequence;
    network->mode = mode;
    network->wake_reasons = reasons;
    for (unsigned i = 0; i < 2u; ++i)
        if (reasons & (1u << i))
            network->wake_count[i] = increment_saturating(network->wake_count[i]);
    return true;
}

bool sdk_time_begin(sdk_time_observation *clock, uint64_t epoch)
{
    if (!clock || !epoch || epoch <= clock->epoch) return false;
    *clock = (sdk_time_observation){.epoch = epoch};
    return true;
}

bool sdk_time_report(sdk_time_observation *clock, uint64_t epoch, uint64_t sequence,
                     uint64_t local_tick, bool synchronized,
                     uint64_t reported_tick, uint64_t uncertainty)
{
    if (!clock || !clock->epoch || epoch != clock->epoch ||
        !sequence || sequence <= clock->sequence || local_tick < clock->local_tick ||
        (!synchronized && (reported_tick || uncertainty)) ||
        (synchronized && clock->synchronized && reported_tick < clock->reported_tick))
        return false;
    *clock = (sdk_time_observation){.epoch = epoch, .sequence = sequence,
                                    .local_tick = local_tick, .reported_tick = reported_tick,
                                    .uncertainty = uncertainty, .synchronized = synchronized};
    return true;
}

bool sdk_time_read(const sdk_time_observation *clock, uint64_t now, uint64_t max_age,
                   uint64_t max_uncertainty, uint64_t *reported_tick, uint64_t *uncertainty)
{
    if (!reported_tick || !uncertainty || reported_tick == uncertainty) return false;
    *reported_tick = 0;
    *uncertainty = 0;
    if (!clock || !clock->epoch || !clock->sequence || !clock->synchronized ||
        now < clock->local_tick || now - clock->local_tick > max_age ||
        clock->uncertainty > max_uncertainty)
        return false;
    *reported_tick = clock->reported_tick;
    *uncertainty = clock->uncertainty;
    return true;
}
