#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
set -euo pipefail
case "${1:?scenario required}" in
  gpio) source="$GITHUB_WORKSPACE/verification/renode/peripherals/gpio" ;;
  pwm) source="$ZEPHYR_BASE/samples/basic/blinky_pwm" ;;
  watchdog) source="$ZEPHYR_BASE/samples/drivers/watchdog" ;;
  can) source="$ZEPHYR_BASE/samples/drivers/can/counter" ;;
  adc) source="$ZEPHYR_BASE/tests/drivers/adc/adc_api" ;;
  ethernet-server) source="$ZEPHYR_BASE/samples/net/sockets/echo_server" ;;
  ethernet-client) source="$ZEPHYR_BASE/samples/net/sockets/echo_client" ;;
  *) echo "Unknown scenario" >&2; exit 2 ;;
esac
out="$GITHUB_WORKSPACE/build/renode-matrix/$1"
west build -p always -b nucleo_h743zi "$source" -d "$out"
sha256sum "$out/zephyr/zephyr.elf" > "$out/elf.sha256"
