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
