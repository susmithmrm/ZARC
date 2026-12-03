// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
#define _GNU_SOURCE
#include "zarc/observation_codec.h"

#include <errno.h>
#include <fcntl.h>
#include <inttypes.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>

enum { EPOCH_BYTES = 8, BUFFER_BYTES = EPOCH_BYTES + ZARC_TEMPERATURE_WIRE_BYTES };

static bool decimal(const char *text, uintmax_t upper, uintmax_t *value)
{
    char *end;
    if (*text < '0' || *text > '9') {
        return false;
    }
    errno = 0;
    const uintmax_t parsed = strtoumax(text, &end, 10);
    if (errno != 0 || *end != '\0' || parsed > upper) {
        return false;
    }
    *value = parsed;
    return true;
}

int main(int argc, char **argv)
{
    uintmax_t fd_number;
    uintmax_t expected_epoch;
    if (argc != 3 || !decimal(argv[1], INT_MAX, &fd_number) || fd_number < 3u ||
        !decimal(argv[2], UINT64_MAX, &expected_epoch) || expected_epoch == 0u ||
        getchar() != 'R') {
        return 2;
    }
    const int fd = (int)fd_number;
    const int required = F_SEAL_GROW | F_SEAL_SHRINK | F_SEAL_WRITE | F_SEAL_SEAL;
    const int seals = fcntl(fd, F_GET_SEALS);
    struct stat detail;
    if (seals < 0 || (seals & required) != required || fstat(fd, &detail) != 0 ||
        !S_ISREG(detail.st_mode) || detail.st_size != BUFFER_BYTES) {
        return 3;
    }
    const uint8_t *raw = mmap(NULL, BUFFER_BYTES, PROT_READ, MAP_SHARED, fd, 0);
    if (raw == MAP_FAILED) {
        return 4;
    }
    if (close(fd) != 0) {
        return 5;
    }
    uint64_t epoch = 0;
    for (unsigned i = 0; i < EPOCH_BYTES; ++i) {
        epoch |= (uint64_t)raw[i] << (8u * i);
    }
    if (epoch != expected_epoch) {
        munmap((void *)raw, BUFFER_BYTES);
        return 6;
    }
    zarc_temperature_value value;
    const bool decoded = zarc_temperature_decode(raw + EPOCH_BYTES, ZARC_TEMPERATURE_WIRE_BYTES, &value);
    if (munmap((void *)raw, BUFFER_BYTES) != 0 || !decoded) {
        return 7;
    }
    return printf("%" PRIu64 ",%" PRId32 ",%u\n", epoch, value.temperature_mc,
                  (unsigned)value.quality) < 0 ? 8 : 0;
}
