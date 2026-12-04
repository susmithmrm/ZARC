# SPDX-License-Identifier: MIT
*** Test Cases ***
Watchdog Starvation Causes Firmware Restart
    Execute Command    mach create "watchdog"
    Execute Command    machine LoadPlatformDescription @${CURDIR}/../nucleo_h743zi.repl
    Execute Command    sysbus LoadELF @${CURDIR}/../../../build/renode-matrix/watchdog/zephyr/zephyr.elf
    Create Terminal Tester    sysbus.usart3    defaultPauseEmulation=true
    Wait For Line On Uart    ZARC-WDT BOOT    timeout=30
    FOR    ${i}    IN RANGE    5
        Wait For Line On Uart    ZARC-WDT FED ${i}
    END
    Wait For Line On Uart    ZARC-WDT STARVING
    Wait For Line On Uart    ZARC-WDT BOOT    timeout=10
