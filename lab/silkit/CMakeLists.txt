# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
cmake_minimum_required(VERSION 3.20)
project(zarc_silkit_recording LANGUAGES C CXX)
find_package(SilKit 5.0.7 EXACT CONFIG REQUIRED)
find_package(Threads REQUIRED)
add_executable(zarc_silkit_recording recording.cpp)
target_compile_features(zarc_silkit_recording PRIVATE cxx_std_17)
target_link_libraries(zarc_silkit_recording PRIVATE SilKit::SilKit Threads::Threads)

add_executable(zarc_silkit_coordinated coordinated.cpp ../../src/control.c)
target_compile_features(zarc_silkit_coordinated PRIVATE cxx_std_17 c_std_17)
target_include_directories(zarc_silkit_coordinated PRIVATE ../../include ../../examples/thermal)
target_link_libraries(zarc_silkit_coordinated PRIVATE SilKit::SilKit Threads::Threads)
