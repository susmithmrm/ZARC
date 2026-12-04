# SPDX-License-Identifier: MIT
*** Keywords ***
Create Node
    [Arguments]    ${name}
    Execute Command    mach create "${name}"
    Execute Command    machine LoadPlatformDescription @${CURDIR}/../nucleo_h743zi.repl
    Execute Command    sysbus LoadELF @${CURDIR}/../../../build/renode-matrix/gpio/zephyr/zephyr.elf

*** Test Cases ***
Observe Physical Pin Mapping And Ordered Telemetry
    Create Node    gpio
    Create Terminal Tester    sysbus.usart3    defaultPauseEmulation=true
    Create LED Tester    sysbus.gpioPortB.green
    Wait For Line On Uart    ZARC-GPIO READY    timeout=30
    Wait For Line On Uart    ZARC-GPIO 0 button=0 led=0
    Assert LED State    false
    Execute Command    sysbus.gpioPortC.button Press
    Wait For Line On Uart    ZARC-GPIO 1 button=1 led=1
    Assert LED State    true
    Execute Command    sysbus.gpioPortC.button Release
    Wait For Line On Uart    ZARC-GPIO 2 button=0 led=0
    Assert LED State    false

Two Nodes Keep Separate State
    Create Node    first
    Create Node    second
    ${first}=    Create Terminal Tester    sysbus.usart3    machine=first    defaultPauseEmulation=true
    ${second}=    Create Terminal Tester    sysbus.usart3    machine=second    defaultPauseEmulation=true
    ${led1}=    Create LED Tester    sysbus.gpioPortB.green    machine=first
    ${led2}=    Create LED Tester    sysbus.gpioPortB.green    machine=second
    Wait For Line On Uart    ZARC-GPIO 0 button=0 led=0    testerId=${first}    timeout=30
    Wait For Line On Uart    ZARC-GPIO 0 button=0 led=0    testerId=${second}    timeout=30
    Execute Command    mach set "first"
    Execute Command    sysbus.gpioPortC.button Press
    Wait For Line On Uart    ZARC-GPIO 1 button=1 led=1    testerId=${first}
    Assert LED State    true    testerId=${led1}
    Assert LED State    false    testerId=${led2}
    Execute Command    mach set "second"
    Execute Command    sysbus.gpioPortC.button Press
    Wait For Line On Uart    ZARC-GPIO 1 button=1 led=1    testerId=${second}
    Assert LED State    true    testerId=${led2}
