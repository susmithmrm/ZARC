/* SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors */
/* SPDX-License-Identifier: MIT */
#define _POSIX_C_SOURCE 200809L
#include "reference_scenario.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#if PLACEMENT == 2
#include <errno.h>
#include <fcntl.h>
#include <limits.h>
#include <signal.h>
#include <sys/stat.h>
#include <unistd.h>
#endif

#if !defined(PLACEMENT) || PLACEMENT < 0 || PLACEMENT > 2
#error Unsupported fixture placement
#endif

int main(int argc, char **argv)
{
    size_t accepted = 0, dropped = 0;
#if PLACEMENT == 2
    if (argc != 2) return 2;
    char *end;
    errno = 0;
    long raw = strtol(argv[1], &end, 10);
    if (errno || *end || raw < 3 || raw > INT_MAX) return 2;
    int observer = (int)raw;
    int flags = fcntl(observer, F_GETFL);
    struct stat identity;
    if (flags < 0 || (flags & O_ACCMODE) != O_WRONLY || fstat(observer, &identity) < 0 ||
        !S_ISFIFO(identity.st_mode) ||
        fcntl(observer, F_SETFL, flags | O_NONBLOCK) < 0 ||
        signal(SIGPIPE, SIG_IGN) == SIG_ERR) return 2;
#else
    (void)argv;
    if (argc != 1) return 2;
#endif
    for (unsigned s = 0; s < ZARC_REFERENCE_SCENARIOS; s++) {
        zarc_reference_scenario scenario = (zarc_reference_scenario)s;
        const char *name = zarc_reference_name(scenario);
        zarc_thermal state;
        if (!zarc_thermal_init(&state, (zarc_thermal_config){25000, 40000, 20})) return 1;
        for (size_t i = 0; i < ZARC_REFERENCE_STEPS; i++) {
            const unsigned now = (unsigned)i * 10u;
            zarc_temperature sample = zarc_reference_input(scenario, i);
            zarc_thermal_result result = zarc_thermal_step(&state, &sample, now);
            if (printf("ZARC_FRAME %s {\"generation\":%u,\"now_ms\":%u,"
                       "\"sequence\":%u,\"measured_ms\":%u,\"temperature_mc\":%d,"
                       "\"input_quality\":%d,\"simulated_demand_permille\":%u,\"fault\":%d}\n",
                       name, (unsigned)i, now, (unsigned)sample.sequence,
                       (unsigned)sample.measured_ms, (int)sample.temperature_mc, (int)sample.quality,
                       (unsigned)result.simulated_demand_permille, (int)result.fault) < 0) return 1;
#if PLACEMENT != 0
            char message[96];
            int len = snprintf(message, sizeof(message), "OBS %s %u %u %d\n", name, (unsigned)i,
                               (unsigned)result.simulated_demand_permille, (int)result.fault);
            if (len <= 0 || (size_t)len >= sizeof(message)) return 1;
#if PLACEMENT == 1
            if (fputs(message, stderr) < 0) return 1;
            accepted++;
#else
            /* Linux pipe records are below PIPE_BUF and never waited on. */
            ssize_t sent = write(observer, message, (size_t)len);
            if (sent == len) {
                accepted++;
            } else if (sent < 0 && (errno == EPIPE || errno == EAGAIN || errno == EWOULDBLOCK)) {
                dropped++;
            } else {
                return 1;
            }
#endif
#endif
        }
    }
    printf("ZARC_REPLAY_COMPLETE\n");
    printf("PLACEMENT_OBSERVER accepted=%zu dropped=%zu\n", accepted, dropped);
    return fflush(stdout) == 0 ? 0 : 1;
}
