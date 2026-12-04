# SPDX-License-Identifier: MIT
*** Test Cases ***
Watchdog Starvation Causes Firmware Restart
    Execute Command    mach create "watchdog"
    Execute Command    machine LoadPlatformDescription @${CURDIR}/../nucleo_h743zi.repl
    Execute Command    sysbus LoadELF @${CURDIR}/../../../build/renode-matrix/watchdog/zephyr/zephyr.elf
    Create Terminal Tester    sysbus.usart3    defaultPauseEmulation=true
    Wait For Line On Uart    Watchdog sample application    timeout=30
    Wait For Line On Uart    Feeding watchdog 5 times
    Wait For Line On Uart    Waiting for reset...
    Wait For Line On Uart    Watchdog sample application    timeout=10
