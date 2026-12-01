/* SPDX-License-Identifier: MIT
 * SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
 */
#include "service.h"

bool sdk_virtual_read(void *context, int32_t *value)
{
    const sdk_virtual_provider *p = context;
    if (!p || !value || !p->available) return false;
    *value = p->value;
    return true;
}
