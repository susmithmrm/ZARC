# SPDX-License-Identifier: MIT
*** Test Cases ***
Native Renode Firmware Receives SIL Kit Echo Through Virtual CAN
    Execute Command    emulation CreateCANHub "canHub"
    Execute Command    mach create "silkit"
    Execute Command    machine LoadPlatformDescription @${CURDIR}/../nucleo_h743zi.repl
    Execute Command    machine LoadPlatformDescriptionFromString "socketcan: CAN.SocketCANBridge @ sysbus { canInterfaceName: \"zarc_vcan\" }"
    Execute Command    connector Connect sysbus.fdcan1 canHub
    Execute Command    connector Connect sysbus.socketcan canHub
    Execute Command    sysbus LoadELF @${CURDIR}/../../../build/renode-matrix/silkit/zephyr/zephyr.elf
    Create Terminal Tester    sysbus.usart3
    Wait For Line On Uart    ZARC-SILKIT ECHO MATCHED    timeout=60
