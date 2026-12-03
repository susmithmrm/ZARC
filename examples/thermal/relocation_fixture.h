/* SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors */
/* SPDX-License-Identifier: MIT */
#ifndef ZARC_RELOCATION_FIXTURE_H
#define ZARC_RELOCATION_FIXTURE_H
#include <stddef.h>
#include "zarc/control.h"

/* In-process, caller-serialized demonstration; not a wire/storage format. */
typedef enum { FIXTURE_SOURCE, FIXTURE_DESTINATION, FIXTURE_PAUSED } fixture_owner;
typedef struct {
    unsigned schema;
    uint64_t handoff_id;
    zarc_thermal_config config;
    uint64_t now_ms, measured_ms, sequence;
    bool fan_on;
} fixture_image;
typedef struct {
    bool sample_dependency_ready;
    bool destination_authority_available;
    size_t workspace_bytes;
    uint64_t transition_budget_ms;
} fixture_allocation;
typedef struct {
    zarc_thermal source, destination;
    fixture_owner owner;
    uint64_t handoff_id, observed_ms, paused_at_ms, transition_budget_ms;
} relocation_fixture;

bool fixture_init(relocation_fixture *fixture, zarc_thermal_config config);
size_t fixture_workspace_size(void);
bool fixture_step(relocation_fixture *fixture, fixture_owner caller, zarc_temperature sample,
                  uint64_t now, zarc_thermal_result *result);
bool fixture_prepare(relocation_fixture *fixture, fixture_allocation allocation, uint64_t now,
                     fixture_image *image);
bool fixture_activate(relocation_fixture *fixture, fixture_image image, zarc_thermal_config expected,
                      fixture_allocation allocation, uint64_t now);
bool fixture_rollback(relocation_fixture *fixture, uint64_t now);
#endif
