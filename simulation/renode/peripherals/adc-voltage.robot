# SPDX-License-Identifier: MIT
*** Test Cases ***
Controlled ADC1 Channel15 Voltage Produces Expected Counts
    Execute Command    mach create "adc-voltage"
    Execute Command    machine LoadPlatformDescription @${CURDIR}/../nucleo_h743zi.repl
    Execute Command    sysbus LoadELF @${CURDIR}/../../../build/renode-matrix/adc-voltage/zephyr/zephyr.elf
    Create Terminal Tester    sysbus.usart3    defaultPauseEmulation=true
    Wait For Line On Uart    ZARC-ADC READY    timeout=30
    Execute Command    sysbus.adcM1S2 SetVoltage 0 15
    Wait For Line On Uart    ZARC-ADC 0 0
    Execute Command    sysbus.adcM1S2 SetVoltage 1650000 15
    Wait For Line On Uart    ZARC-ADC 1 32768
    Execute Command    sysbus.adcM1S2 SetVoltage 3300000 15
    Wait For Line On Uart    ZARC-ADC 2 65535
