# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
cmake_minimum_required(VERSION 3.20)
find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})
project(zarc_native_autonomy)
target_sources(app PRIVATE main.c ../../../src/control.c)
target_include_directories(app PRIVATE ../../../include ../../../examples/thermal)
