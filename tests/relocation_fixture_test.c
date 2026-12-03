/* SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors */
/* SPDX-License-Identifier: MIT */
#include "relocation_fixture.h"
#include "reference_scenario.h"
#include <assert.h>
#include <stdio.h>

static const zarc_thermal_config config = {30000, 40000, 20};
static const uint16_t nominal[] = {0, 0, 1000, 1000, 0};

static fixture_allocation allocation(void)
{
    return (fixture_allocation){true, true, fixture_workspace_size(), 5};
}

static relocation_fixture warm_state(void)
{
    relocation_fixture fixture;
    assert(fixture_init(&fixture, config));
    for (size_t i = 0; i < 3; i++) {
        zarc_thermal_result result;
        assert(fixture_step(&fixture, FIXTURE_SOURCE,
                            zarc_reference_input(ZARC_REFERENCE_NOMINAL, i), i * 10, &result));
        assert(result.simulated_demand_permille == nominal[i] && result.fault == ZARC_FAULT_NONE);
    }
    return fixture;
}

static void refuses_step(relocation_fixture *fixture, fixture_owner caller)
{
    zarc_thermal_result result = {123, ZARC_FAULT_STALE};
    assert(!fixture_step(fixture, caller, zarc_reference_input(ZARC_REFERENCE_NOMINAL, 3), 30, &result));
    assert(result.simulated_demand_permille == 123 && result.fault == ZARC_FAULT_STALE);
}

static void compare_continuation(relocation_fixture *fixture, fixture_owner owner)
{
    zarc_thermal oracle;
    assert(zarc_thermal_init(&oracle, config));
    for (size_t i = 0; i < ZARC_REFERENCE_STEPS; i++) {
        zarc_temperature sample = zarc_reference_input(ZARC_REFERENCE_NOMINAL, i);
        zarc_thermal_result expected = zarc_thermal_step(&oracle, &sample, i * 10);
        if (i < 3) {
            continue;
        }
        zarc_thermal_result result;
        assert(fixture_step(fixture, owner, sample, i * 10, &result));
        assert(result.simulated_demand_permille == expected.simulated_demand_permille);
        assert(result.simulated_demand_permille == nominal[i]);
        assert(result.fault == expected.fault && result.fault == ZARC_FAULT_NONE);
    }
}

static void success(void)
{
    relocation_fixture fixture = warm_state();
    fixture_image image;
    refuses_step(&fixture, FIXTURE_DESTINATION);
    assert(fixture_prepare(&fixture, allocation(), 21, &image));
    refuses_step(&fixture, FIXTURE_SOURCE);
    refuses_step(&fixture, FIXTURE_DESTINATION);
    assert(!fixture_activate(&fixture, image, config, allocation(), 20));
    assert(fixture_activate(&fixture, image, config, allocation(), 26));
    refuses_step(&fixture, FIXTURE_SOURCE);
    assert(!fixture_rollback(&fixture, 26));
    compare_continuation(&fixture, FIXTURE_DESTINATION);
}

static void preserves_low_state_and_sequence(void)
{
    relocation_fixture fixture;
    fixture_image image;
    zarc_thermal_result result;
    assert(fixture_init(&fixture, config));
    assert(fixture_step(&fixture, FIXTURE_SOURCE,
                        zarc_reference_input(ZARC_REFERENCE_NOMINAL, 0), 0, &result));
    assert(result.simulated_demand_permille == 0 && result.fault == ZARC_FAULT_NONE);
    assert(fixture_prepare(&fixture, allocation(), 1, &image));
    assert(fixture_activate(&fixture, image, config, allocation(), 2));
    assert(fixture_step(&fixture, FIXTURE_DESTINATION,
                        zarc_reference_input(ZARC_REFERENCE_NOMINAL, 1), 10, &result));
    assert(result.simulated_demand_permille == 0 && result.fault == ZARC_FAULT_NONE);
    fixture = warm_state();
    assert(fixture_prepare(&fixture, allocation(), 21, &image));
    assert(fixture_activate(&fixture, image, config, allocation(), 22));
    assert(fixture_step(&fixture, FIXTURE_DESTINATION,
                        zarc_reference_input(ZARC_REFERENCE_NOMINAL, 2), 22, &result));
    assert(result.fault == ZARC_FAULT_SEQUENCE);
}

static void refusal_and_recovery(void)
{
    relocation_fixture fixture = warm_state();
    fixture_image image = {.schema = 123};
    fixture_allocation proposed = allocation();
    proposed.workspace_bytes--;
    assert(!fixture_prepare(&fixture, proposed, 21, &image) && image.schema == 123);
    proposed = allocation();
    proposed.destination_authority_available = false;
    assert(!fixture_prepare(&fixture, proposed, 21, &image) && fixture.owner == FIXTURE_SOURCE);
    assert(fixture_prepare(&fixture, allocation(), 21, &image));
    fixture_image bad = image;
    bad.schema++;
    assert(!fixture_activate(&fixture, bad, config, allocation(), 22));
    bad = image;
    bad.sequence++;
    assert(!fixture_activate(&fixture, bad, config, allocation(), 22));
    zarc_thermal_config incompatible = config;
    incompatible.off_mc++;
    assert(!fixture_activate(&fixture, image, incompatible, allocation(), 23));
    proposed = allocation();
    proposed.sample_dependency_ready = false;
    assert(!fixture_activate(&fixture, image, config, proposed, 24));
    assert(!fixture_activate(&fixture, image, config, allocation(), 27));
    assert(fixture.owner == FIXTURE_PAUSED && !fixture.destination.initialized);
    assert(!fixture_rollback(&fixture, 26));
    assert(fixture_rollback(&fixture, 27));
    fixture_image new_image;
    assert(fixture_prepare(&fixture, allocation(), 27, &new_image));
    assert(new_image.handoff_id != image.handoff_id);
    assert(!fixture_activate(&fixture, image, config, allocation(), 28));
    assert(fixture_rollback(&fixture, 28));
    refuses_step(&fixture, FIXTURE_DESTINATION);
    compare_continuation(&fixture, FIXTURE_SOURCE);
}

static void unobserved_and_faulted_refused(void)
{
    relocation_fixture fixture;
    fixture_image image;
    zarc_thermal_result result;
    assert(fixture_init(&fixture, config));
    assert(!fixture_prepare(&fixture, allocation(), 0, &image));
    assert(fixture_step(&fixture, FIXTURE_SOURCE,
                        (zarc_temperature){0, 0, 20000, ZARC_QUALITY_INVALID}, 0, &result));
    assert(result.fault == ZARC_FAULT_QUALITY);
    assert(!fixture_prepare(&fixture, allocation(), 1, &image));
    fixture = warm_state();
    fixture.handoff_id = UINT64_MAX;
    assert(!fixture_prepare(&fixture, allocation(), 21, &image));
    assert(fixture.owner == FIXTURE_SOURCE);
}

int main(void)
{
    success();
    preserves_low_state_and_sequence();
    refusal_and_recovery();
    unobserved_and_faulted_refused();
    puts("{\"schema\":1,\"fixture\":\"thermal-handoff\",\"evidence\":\"HOST_LOGICAL_ONLY\","
         "\"success\":\"ORACLE_MATCH\",\"failure_recovery\":\"ORIGINAL_OWNER_RESUMED\","
         "\"physical_execution\":\"NOT RUN\",\"approval\":\"OPEN\"}");
    return 0;
}
