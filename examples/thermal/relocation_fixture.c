/* SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors */
/* SPDX-License-Identifier: MIT */
#include "relocation_fixture.h"

enum { IMAGE_SCHEMA = 1 };

size_t fixture_workspace_size(void)
{
    /* Resident state and exported image; this is not a stack high-water measurement. */
    return sizeof(relocation_fixture) + sizeof(fixture_image);
}

bool fixture_init(relocation_fixture *fixture, zarc_thermal_config config)
{
    *fixture = (relocation_fixture){.owner = FIXTURE_PAUSED};
    if (!zarc_thermal_init(&fixture->source, config)) {
        return false;
    }
    fixture->owner = FIXTURE_SOURCE;
    return true;
}

static bool observe(relocation_fixture *fixture, uint64_t now)
{
    if (now < fixture->observed_ms) {
        return false;
    }
    fixture->observed_ms = now;
    return true;
}

bool fixture_step(relocation_fixture *fixture, fixture_owner caller, zarc_temperature sample,
                  uint64_t now, zarc_thermal_result *result)
{
    if ((caller != FIXTURE_SOURCE && caller != FIXTURE_DESTINATION) ||
        caller != fixture->owner || !observe(fixture, now)) {
        return false;
    }
    zarc_thermal *state = caller == FIXTURE_SOURCE ? &fixture->source : &fixture->destination;
    *result = zarc_thermal_step(state, &sample, now);
    return true;
}

static bool allocated(fixture_allocation allocation)
{
    return allocation.sample_dependency_ready && allocation.destination_authority_available &&
           allocation.workspace_bytes >= fixture_workspace_size() &&
           allocation.transition_budget_ms > 0;
}

static bool same_config(zarc_thermal_config a, zarc_thermal_config b)
{
    return a.off_mc == b.off_mc && a.on_mc == b.on_mc && a.maximum_age_ms == b.maximum_age_ms;
}

bool fixture_prepare(relocation_fixture *fixture, fixture_allocation allocation, uint64_t now,
                     fixture_image *image)
{
    const zarc_thermal *source = &fixture->source;
    if (fixture->owner != FIXTURE_SOURCE || !observe(fixture, now) || !allocated(allocation) ||
        fixture->handoff_id == UINT64_MAX || !source->initialized || !source->observed ||
        source->fault != ZARC_FAULT_NONE) {
        return false;
    }
    fixture->handoff_id++;
    *image = (fixture_image){.schema = IMAGE_SCHEMA, .handoff_id = fixture->handoff_id,
                            .config = source->config, .now_ms = source->last_now_ms,
                            .measured_ms = source->last_measured_ms,
                            .sequence = source->last_sequence, .fan_on = source->fan_on};
    fixture->paused_at_ms = now;
    fixture->transition_budget_ms = allocation.transition_budget_ms;
    fixture->owner = FIXTURE_PAUSED;
    return true;
}

bool fixture_activate(relocation_fixture *fixture, fixture_image image, zarc_thermal_config expected,
                      fixture_allocation allocation, uint64_t now)
{
    const zarc_thermal *source = &fixture->source;
    if (fixture->owner != FIXTURE_PAUSED || !source->initialized || !source->observed ||
        !observe(fixture, now) || !allocated(allocation) ||
        allocation.transition_budget_ms != fixture->transition_budget_ms ||
        now - fixture->paused_at_ms > fixture->transition_budget_ms ||
        image.schema != IMAGE_SCHEMA || image.handoff_id != fixture->handoff_id ||
        !same_config(expected, image.config) || !same_config(source->config, image.config) ||
        image.now_ms != source->last_now_ms || image.measured_ms != source->last_measured_ms ||
        image.sequence != source->last_sequence || image.fan_on != source->fan_on) {
        return false;
    }
    zarc_thermal staged;
    if (!zarc_thermal_init(&staged, expected)) {
        return false;
    }
    staged.observed = true;
    staged.last_now_ms = image.now_ms;
    staged.last_measured_ms = image.measured_ms;
    staged.last_sequence = image.sequence;
    staged.fan_on = image.fan_on;
    fixture->destination = staged;
    fixture->owner = FIXTURE_DESTINATION;
    return true;
}

bool fixture_rollback(relocation_fixture *fixture, uint64_t now)
{
    if (fixture->owner != FIXTURE_PAUSED || !fixture->source.initialized ||
        !fixture->source.observed || !observe(fixture, now)) {
        return false;
    }
    fixture->destination = (zarc_thermal){0};
    fixture->owner = FIXTURE_SOURCE;
    return true;
}
