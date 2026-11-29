/* SPDX-License-Identifier: MIT
 * Copyright (c) 2026 Susmith Manalil Radhakrishnan
 * Isolated host fixture interface; not a product ABI.
 */
#ifndef WP01_SAMPLE_CONTRACT_H
#define WP01_SAMPLE_CONTRACT_H
#include <stdbool.h>
#include <stdint.h>
struct wp01_sample {
    uint16_t value;
    bool valid;
};
struct wp01_sample wp01_source(uint16_t input);
bool wp01_view(struct wp01_sample sample, uint16_t *out);
#endif
