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
ZTEST_SUITE(zarc_sdk_template, NULL, NULL, NULL, NULL, NULL);
#else
int main(void)
{
    int result = exercise();
    if (result == 0) result = exercise_coherent_group();
#ifdef ZARC_SDK_DOMAIN_PACK
    if (result == 0) result = exercise_pack();
#endif
    return result;
}
#endif
