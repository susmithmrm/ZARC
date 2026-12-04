# SPDX-License-Identifier: MIT
*** Keywords ***
Create Connected Node
    [Arguments]    ${name}    ${image}
    Execute Command    mach create "${name}"
    Execute Command    machine LoadPlatformDescription @${CURDIR}/../nucleo_h743zi.repl
    Execute Command    sysbus LoadELF @${CURDIR}/../../../build/renode-matrix/${image}/zephyr/zephyr.elf
    Execute Command    connector Connect sysbus.ethernet switch

*** Test Cases ***
Two Native Network Stacks Exchange Echo Payload
    Execute Command    emulation CreateSwitch "switch"
    Create Connected Node    server    ethernet-server
    ${server}=    Create Terminal Tester    sysbus.usart3    machine=server    defaultPauseEmulation=true
    Wait For Line On Uart    Run echo server    testerId=${server}    timeout=90
    Wait For Line On Uart    Waiting for TCP connection    testerId=${server}    timeout=90
    # Second native listener must be ready before starting the peer.
    Wait For Line On Uart    Waiting for TCP connection    testerId=${server}    timeout=90
    Create Connected Node    client    ethernet-client
    ${client}=    Create Terminal Tester    sysbus.usart3    machine=client    defaultPauseEmulation=true
    Wait For Line On Uart    Received and compared    testerId=${client}    timeout=90
    Wait For Line On Uart    Received and compared    testerId=${client}    timeout=30
