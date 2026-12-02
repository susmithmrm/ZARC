// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
/* Optional observation-only fixture, no runtime control effect. */
const char zarc_fixture_observation_data[] = "ZARC_OPTIONAL_OBSERVATION_FIXTURE_V1";
const char *zarc_fixture_observation_tag(void)
{
    return zarc_fixture_observation_data;
}
