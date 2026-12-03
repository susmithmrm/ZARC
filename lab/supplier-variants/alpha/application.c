// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
/* Public synthetic placeholder; no third-party or proprietary application data. */
#include "zarc/control.h"

zarc_thermal_config supplier_fixture_config(void)
{
    return (zarc_thermal_config){25000, 40000, 20};
}

const char *supplier_fixture_marker(void)
{
    return "ZARC_PUBLIC_ALPHA_MARKER_2026";
}
