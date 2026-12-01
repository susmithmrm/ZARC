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

#ifdef __ZEPHYR__
#include <zephyr/ztest.h>
ZTEST(zarc_sdk_template, test_lifecycle_and_read_only_provider)
{
    zassert_equal(exercise(), 0, "SDK template fixture");
}
ZTEST_SUITE(zarc_sdk_template, NULL, NULL, NULL, NULL, NULL);
#else
int main(void)
{
    return exercise();
}
#endif
