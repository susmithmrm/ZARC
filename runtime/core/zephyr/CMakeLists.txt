# SPDX-License-Identifier: MIT
cmake_minimum_required(VERSION 3.20)
find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})
project(zarc_core_preflight)
target_include_directories(app PRIVATE ../include)
target_sources(app PRIVATE ../src/core.c ../tests/test_core.c src/main.c)
