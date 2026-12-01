# SPDX-License-Identifier: MIT
cmake_minimum_required(VERSION 3.20.0)
find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})
project(zarc_sdk_template LANGUAGES C)
set(ZARC_ROOT ${CMAKE_CURRENT_SOURCE_DIR}/../../..)
set(SAMPLE ${ZARC_ROOT}/apps/sdk-template)
target_include_directories(app PRIVATE ${ZARC_ROOT}/include ${SAMPLE})
target_sources(app PRIVATE ${SAMPLE}/service.c ${SAMPLE}/virtual_provider.c
    ${SAMPLE}/selftest.c ${ZARC_ROOT}/src/composition.c)
