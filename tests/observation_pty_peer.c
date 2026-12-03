// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
#include "zarc/observation_codec.h"

#include <errno.h>
#include <inttypes.h>
#include <stdio.h>
#include <unistd.h>

static bool transfer(int fd, uint8_t *bytes, size_t count, bool sending)
{
    size_t done = 0;
    while (done < count) {
        const ssize_t step = sending ? write(fd, bytes + done, count - done) :
                                       read(fd, bytes + done, count - done);
        if (step < 0 && errno == EINTR) {
            continue;
        }
        if (step <= 0) {
            return false;
        }
        done += (size_t)step;
    }
    return true;
}

int main(void)
{
    if (!isatty(STDIN_FILENO) || !isatty(STDOUT_FILENO)) {
        return 2;
    }
    for (unsigned i = 0; i < 3u; ++i) {
        uint8_t frame[ZARC_TEMPERATURE_WIRE_BYTES];
        zarc_temperature_value value;
        if (!transfer(STDIN_FILENO, frame, sizeof(frame), false) ||
            !zarc_temperature_decode(frame, sizeof(frame), &value) ||
            !zarc_temperature_encode(value, frame, sizeof(frame)) ||
            !transfer(STDOUT_FILENO, frame, sizeof(frame), true)) {
            return 3;
        }
        if (fprintf(stderr, "%" PRId32 ",%u\n", value.temperature_mc, (unsigned)value.quality) < 0) {
            return 4;
        }
    }
    return 0;
}
