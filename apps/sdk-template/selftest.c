/* SPDX-License-Identifier: MIT
 * SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
 */
#include "service.h"
#include <stdio.h>
#define CHECK(x) do { if (!(x)) { fprintf(stderr, "line %d: %s\n", __LINE__, #x); return 1; } } while (0)

static int exercise(void)
{
    sdk_virtual_provider first = {.value = 7, .available = true};
    sdk_virtual_provider second = {.value = -3, .available = true};
    sdk_service a = {.read = sdk_virtual_read, .provider = &first};
    sdk_service b = {.read = sdk_virtual_read, .provider = &second};
    zarc_service_descriptor services[] = {
        sdk_service_descriptor(&a, 1, true), sdk_service_descriptor(&b, 42, false)
    };
    zarc_composition c = {0};
    sdk_observation observation = {0};
    CHECK(!sdk_service_read(&c, 1, &a, &observation));
    CHECK(observation.quality == ZARC_SAMPLE_UNKNOWN && observation.value == 0);
    CHECK(zarc_composition_configure(&c, services, 2) == ZARC_COMPOSITION_OK);
    CHECK(zarc_composition_start(&c) == ZARC_COMPOSITION_OK);
    CHECK(sdk_service_read(&c, 1, &a, &observation) && observation.value == 7);
    CHECK(sdk_service_read(&c, 42, &b, &observation) && observation.value == -3);
    CHECK(!sdk_service_read(&c, 1, &b, &observation) && observation.quality == ZARC_SAMPLE_UNKNOWN);
    second.available = false;
    CHECK(!sdk_service_read(&c, 42, &b, &observation));
    CHECK(observation.quality == ZARC_SAMPLE_FAULT && observation.value == 0);
    CHECK(sdk_service_read(&c, 1, &a, &observation) && observation.value == 7);
    CHECK(zarc_composition_quiesce(&c, 1, 2) == ZARC_COMPOSITION_OK);
    CHECK(!sdk_service_read(&c, 1, &a, &observation) && observation.quality == ZARC_SAMPLE_UNKNOWN);
    CHECK(zarc_composition_suspend(&c) == ZARC_COMPOSITION_OK);
    CHECK(zarc_composition_resume(&c) == ZARC_COMPOSITION_OK);
    second.available = true;
    second.value = 11;
    CHECK(sdk_service_read(&c, 42, &b, &observation) && observation.value == 11);
    CHECK(zarc_composition_quiesce(&c, 3, 4) == ZARC_COMPOSITION_OK);
    CHECK(zarc_composition_stop(&c) == ZARC_COMPOSITION_OK);
    CHECK(!sdk_service_read(&c, 42, &b, &observation));
    CHECK(!a.initialized && !b.initialized);
    /* Unavailable optional provider during initialization must not disable
     * the required independently allocated service. */
    b.provider = NULL;
    CHECK(zarc_composition_configure(&c, services, 2) == ZARC_COMPOSITION_OK);
    CHECK(zarc_composition_start(&c) == ZARC_COMPOSITION_DEGRADED);
    CHECK(zarc_composition_required_ready(&c));
    CHECK(!sdk_service_read(&c, 42, &b, &observation));
    CHECK(sdk_service_read(&c, 1, &a, &observation) && observation.value == 7);
    CHECK(zarc_composition_quiesce(&c, 5, 6) == ZARC_COMPOSITION_OK);
    CHECK(zarc_composition_stop(&c) == ZARC_COMPOSITION_OK);
    /* Single-service placement uses exactly the same generic and example code. */
    CHECK(zarc_composition_configure(&c, services, 1) == ZARC_COMPOSITION_OK);
    CHECK(zarc_composition_start(&c) == ZARC_COMPOSITION_OK);
    CHECK(!sdk_service_read(&c, 42, &b, &observation));
    CHECK(sdk_service_read(&c, 1, &a, &observation) && observation.value == 7);
    CHECK(zarc_composition_quiesce(&c, 7, 8) == ZARC_COMPOSITION_OK);
    CHECK(zarc_composition_stop(&c) == ZARC_COMPOSITION_OK);
    return 0;
}


/* Isolated read-only domain builds; all identifiers and values are fixtures. */
#ifdef ZARC_SDK_DOMAIN_PACK
#if ZARC_SDK_DOMAIN_PACK == 1
#define PACK_ID 101
#define PACK_LOW 0
#define PACK_HIGH 1
#elif ZARC_SDK_DOMAIN_PACK == 2
#define PACK_ID 102
#define PACK_LOW -100
#define PACK_HIGH 100
#elif ZARC_SDK_DOMAIN_PACK == 3
#define PACK_ID 103
#define PACK_LOW -40
#define PACK_HIGH 120
#else
#error Unknown synthetic domain pack
#endif

static int exercise_pack(void)
{
    sdk_virtual_provider p = {.value = PACK_LOW, .available = true};
    sdk_service s = {.read = sdk_virtual_read, .provider = &p};
    zarc_service_descriptor service = sdk_service_descriptor(&s, PACK_ID, true);
    zarc_composition c = {0};
    sdk_observation out = {0};
    CHECK(zarc_composition_configure(&c, &service, 1) == ZARC_COMPOSITION_OK);
    CHECK(zarc_composition_start(&c) == ZARC_COMPOSITION_OK);
    CHECK(sdk_service_read(&c, PACK_ID, &s, &out));
    CHECK(out.quality == ZARC_SAMPLE_VALID && out.value == PACK_LOW);
    p.value = PACK_HIGH;
    CHECK(sdk_service_read(&c, PACK_ID, &s, &out));
    CHECK(out.quality == ZARC_SAMPLE_VALID && out.value == PACK_HIGH);
    p.available = false;
    CHECK(!sdk_service_read(&c, PACK_ID, &s, &out));
    CHECK(out.quality == ZARC_SAMPLE_FAULT && out.value == 0);
    CHECK(zarc_composition_quiesce(&c, 1, 2) == ZARC_COMPOSITION_OK);
    CHECK(zarc_composition_stop(&c) == ZARC_COMPOSITION_OK);
    CHECK(!sdk_service_read(&c, PACK_ID, &s, &out));
    return 0;
}
#endif


static int exercise_coherent_group(void)
{
    sdk_group group = {0};
    sdk_group_snapshot out = {0};
    const sdk_observation one = {.quality = ZARC_SAMPLE_VALID, .value = 11};
    const sdk_observation two = {.quality = ZARC_SAMPLE_VALID, .value = -22};
    const sdk_observation stale = {.quality = ZARC_SAMPLE_STALE, .value = 99};
    CHECK(!sdk_group_read(&group, &out));
    CHECK(!sdk_group_offer(&group, 1, 1, 0, one));
    CHECK(!sdk_group_begin(&group, 0));
    CHECK(sdk_group_begin(&group, 1));
    CHECK(!sdk_group_offer(&group, 1, 0, 0, one));
    CHECK(!sdk_group_offer(&group, 1, 1, SDK_GROUP_MEMBERS, one));
    CHECK(sdk_group_offer(&group, 1, 1, 0, one));
    CHECK(!sdk_group_read(&group, &out));
    /* Interleaved producers: a later generation discards the incomplete old one. */
    CHECK(sdk_group_offer(&group, 1, 2, 1, two));
    CHECK(!sdk_group_offer(&group, 1, 1, 1, two));
    CHECK(!sdk_group_read(&group, &out));
    CHECK(sdk_group_offer(&group, 1, 2, 0, one));
    CHECK(sdk_group_read(&group, &out));
    CHECK(out.epoch == 1 && out.generation == 2 && out.values[0] == 11 && out.values[1] == -22);
    CHECK(!sdk_group_offer(&group, 1, 2, 0, two));
    CHECK(!sdk_group_read(&group, &out));
    CHECK(out.epoch == 0 && out.generation == 0 && out.values[0] == 0 && out.values[1] == 0);
    CHECK(sdk_group_offer(&group, 1, 3, 0, one));
    CHECK(sdk_group_offer(&group, 1, 3, 1, stale));
    CHECK(!sdk_group_read(&group, &out));
    CHECK(sdk_group_offer(&group, 1, 4, 0, one));
    CHECK(sdk_group_offer(&group, 1, 4, 1, two));
    CHECK(sdk_group_read(&group, &out) && out.generation == 4);
    CHECK(!sdk_group_begin(&group, 1));
    CHECK(sdk_group_begin(&group, 2));
    CHECK(!sdk_group_offer(&group, 1, 5, 0, one));
    CHECK(!sdk_group_read(&group, &out));
    CHECK(sdk_group_offer(&group, 2, UINT64_MAX, 0, one));
    CHECK(sdk_group_offer(&group, 2, UINT64_MAX, 1, two));
    CHECK(sdk_group_read(&group, &out) && out.generation == UINT64_MAX);
    CHECK(!sdk_group_offer(&group, 2, 1, 0, one));
    return 0;
}


static int exercise_event_policy(void)
{
    sdk_event events[2] = {0};
    CHECK(sdk_event_begin(&events[0], 1, true));
    CHECK(sdk_event_begin(&events[1], 1, false));
    CHECK(sdk_event_policy(&events[0], true, false));
    CHECK(sdk_event_policy(&events[1], true, true));
    CHECK(sdk_event_observe(&events[0], 1, 1, 10, ZARC_SAMPLE_VALID, false));
    CHECK(sdk_event_observe(&events[1], 1, 1, 10, ZARC_SAMPLE_VALID, false));
    CHECK(sdk_event_availability(events, 3, 10, 5) == SDK_AVAIL_AVAILABLE);
    CHECK(sdk_event_observe(&events[0], 1, 2, 11, ZARC_SAMPLE_VALID, true));
    CHECK(events[0].state == SDK_EVENT_PENDING);
    CHECK(sdk_event_availability(events, 3, 11, 5) == SDK_AVAIL_UNKNOWN);
    CHECK(!sdk_event_observe(&events[0], 1, 2, 11, ZARC_SAMPLE_VALID, true));
    CHECK(sdk_event_observe(&events[0], 1, 3, 12, ZARC_SAMPLE_VALID, true));
    CHECK(events[0].state == SDK_EVENT_QUALIFIED && events[0].recorded_faults == 2);
    CHECK(sdk_event_availability(events, 3, 12, 5) == SDK_AVAIL_INHIBITED);
    CHECK(sdk_event_availability(events, 2, 12, 5) == SDK_AVAIL_AVAILABLE);
    CHECK(sdk_event_policy(&events[0], false, false));
    CHECK(sdk_event_observe(&events[0], 1, 4, 13, ZARC_SAMPLE_VALID, true));
    CHECK(events[0].state == SDK_EVENT_UNKNOWN && events[0].recorded_faults == 3);
    CHECK(sdk_event_availability(events, 1, 13, 5) == SDK_AVAIL_UNKNOWN);
    CHECK(sdk_event_policy(&events[0], true, false));
    CHECK(sdk_event_availability(events, 1, 13, 5) == SDK_AVAIL_UNKNOWN);
    CHECK(sdk_event_observe(&events[0], 1, 5, 14, ZARC_SAMPLE_VALID, false));
    CHECK(sdk_event_availability(events, 1, 14, 5) == SDK_AVAIL_AVAILABLE);
    CHECK(sdk_event_availability(events, 1, 20, 5) == SDK_AVAIL_UNKNOWN);
    CHECK(sdk_event_policy(&events[1], true, false));
    CHECK(sdk_event_observe(&events[1], 1, 2, 14, ZARC_SAMPLE_VALID, true));
    CHECK(events[1].recorded_faults == 0 && events[1].state == SDK_EVENT_PENDING);
    CHECK(sdk_event_observe(&events[1], 1, 3, 15, ZARC_SAMPLE_STALE, false));
    CHECK(events[1].state == SDK_EVENT_UNKNOWN);
    CHECK(!sdk_event_observe(&events[1], 1, 4, 14, ZARC_SAMPLE_VALID, false));
    CHECK(!sdk_event_observe(&events[1], 1, 4, 16, ZARC_SAMPLE_UNKNOWN, true));
    CHECK(sdk_event_begin(&events[0], 2, true));
    CHECK(events[0].recorded_faults == 3 && !events[0].enabled);
    CHECK(!sdk_event_observe(&events[0], 1, 6, 16, ZARC_SAMPLE_VALID, false));
    CHECK(sdk_event_availability(events, 0, 16, 5) == SDK_AVAIL_UNKNOWN);
    return 0;
}

static int exercise_network_and_time(void)
{
    sdk_network_observation network = {0}, independent = {0};
    CHECK(sdk_network_begin(&network, 1) && sdk_network_begin(&independent, 1));
    CHECK(sdk_network_report(&network, 1, 1, SDK_NET_ASLEEP, 0));
    CHECK(sdk_network_report(&independent, 1, 1, SDK_NET_AWAKE, 0));
    CHECK(!sdk_network_report(&network, 1, 2, SDK_NET_ASLEEP, 1));
    CHECK(sdk_network_report(&network, 1, 2, SDK_NET_AWAKE, 3));
    CHECK(network.wake_count[0] == 1 && network.wake_count[1] == 1);
    CHECK(!sdk_network_report(&network, 1, 2, SDK_NET_AWAKE, 3));
    CHECK(sdk_network_report(&network, 1, 3, SDK_NET_AWAKE, 1));
    CHECK(network.wake_count[0] == 2 && network.wake_count[1] == 1);
    CHECK(sdk_network_report(&network, 1, 4, SDK_NET_UNAVAILABLE, 0));
    CHECK(network.wake_reasons == 0 && independent.mode == SDK_NET_AWAKE);
    CHECK(sdk_network_begin(&network, 2));
    CHECK(network.mode == SDK_NET_UNKNOWN && network.wake_count[0] == 0);
    CHECK(!sdk_network_report(&network, 1, 5, SDK_NET_AWAKE, 0));
    CHECK(!sdk_network_report(&network, 2, 1, SDK_NET_AWAKE, 4));
    sdk_time_observation clock = {0};
    uint64_t remote = 9, uncertainty = 9;
    CHECK(!sdk_time_read(&clock, 0, 5, 3, &remote, &uncertainty));
    CHECK(remote == 0 && uncertainty == 0);
    CHECK(sdk_time_begin(&clock, 1));
    CHECK(sdk_time_report(&clock, 1, 1, 10, true, 1000, 3));
    CHECK(sdk_time_read(&clock, 15, 5, 3, &remote, &uncertainty));
    CHECK(remote == 1000 && uncertainty == 3);
    CHECK(!sdk_time_read(&clock, 16, 5, 3, &remote, &uncertainty));
    CHECK(!sdk_time_read(&clock, 15, 5, 2, &remote, &uncertainty));
    CHECK(!sdk_time_read(&clock, 9, 5, 3, &remote, &uncertainty));
    CHECK(!sdk_time_report(&clock, 1, 2, 11, true, 999, 3));
    CHECK(!sdk_time_report(&clock, 1, 2, 9, true, 1001, 3));
    CHECK(sdk_time_report(&clock, 1, 2, 11, false, 0, 0));
    CHECK(!sdk_time_read(&clock, 11, 5, 3, &remote, &uncertainty));
    CHECK(sdk_time_begin(&clock, 2));
    CHECK(!sdk_time_report(&clock, 1, 3, 12, true, 1002, 1));
    CHECK(sdk_time_report(&clock, 2, 1, 12, true, 50, 1));
    CHECK(sdk_time_read(&clock, 12, 5, 3, &remote, &uncertainty));
    CHECK(remote == 50 && uncertainty == 1);
    return 0;
}

#ifdef __ZEPHYR__
#include <zephyr/ztest.h>
ZTEST(zarc_sdk_template, test_lifecycle_and_read_only_provider)
{
    zassert_equal(exercise(), 0, "SDK template fixture");
}
ZTEST(zarc_sdk_template, test_coherent_group)
{
    zassert_equal(exercise_coherent_group(), 0, "coherent group fixture");
}
ZTEST(zarc_sdk_template, test_event_policy)
{
    zassert_equal(exercise_event_policy(), 0, "event policy fixture");
}
ZTEST(zarc_sdk_template, test_network_and_time)
{
    zassert_equal(exercise_network_and_time(), 0, "network and time fixture");
}
ZTEST_SUITE(zarc_sdk_template, NULL, NULL, NULL, NULL, NULL);
#else
int main(void)
{
    int result = exercise();
    if (result == 0) result = exercise_coherent_group();
    if (result == 0) result = exercise_event_policy();
    if (result == 0) result = exercise_network_and_time();
#ifdef ZARC_SDK_DOMAIN_PACK
    if (result == 0) result = exercise_pack();
#endif
    return result;
}
#endif
