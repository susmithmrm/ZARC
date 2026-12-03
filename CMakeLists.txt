cmake_minimum_required(VERSION 3.20)
project(zarc VERSION 0.1.0 LANGUAGES C)
set(CMAKE_C_STANDARD 17)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)

add_library(zarc STATIC src/control.c src/observation_codec.c)
target_include_directories(zarc PUBLIC include)
add_executable(zarc_demo examples/thermal/main.c)
target_link_libraries(zarc_demo PRIVATE zarc)
add_executable(zarc_record examples/thermal/record.c)
target_link_libraries(zarc_record PRIVATE zarc)

include(CTest)
if(BUILD_TESTING)
  add_executable(zarc_tests tests/control_test.c)
  add_executable(zarc_seeded examples/thermal/seeded.c)
  target_link_libraries(zarc_seeded PRIVATE zarc)
  target_link_libraries(zarc_tests PRIVATE zarc)
  add_executable(zarc_codec_tests tests/observation_codec_test.c)
  target_link_libraries(zarc_codec_tests PRIVATE zarc)
  add_test(NAME observation_codec_contract COMMAND zarc_codec_tests)
  add_test(NAME control_contract COMMAND zarc_tests)
  add_test(NAME reference_experiment COMMAND zarc_demo)
  find_package(Python3 3.10 REQUIRED COMPONENTS Interpreter)
  add_test(NAME composition_contract
    COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/test_compose.py)
  add_test(NAME reference_recording
    COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/test_reference_lab.py $<TARGET_FILE:zarc_record>)
  add_test(NAME native_replay_ingestion
    COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/test_native_replay.py $<TARGET_FILE:zarc_record>)
  add_test(NAME review_readiness
    COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/test_review_readiness.py)
  add_test(NAME engineering_facts
    COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/test_engineering_facts.py)
  add_test(NAME change_impact
    COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/test_change_impact.py)
  add_test(NAME observation_topology
    COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/test_observation_topology.py)
  add_test(NAME qemu_replay_ingestion
    COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/test_qemu_replay.py $<TARGET_FILE:zarc_record>)
  add_test(NAME diagnostic_observation_contract
    COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/test_diagnostic_observation.py $<TARGET_FILE:zarc_record>)
  # Dependency-free candidate regressions belong in the default host suite.
  add_test(NAME provider_evidence_ingestion
    COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/test_provider_evidence.py $<TARGET_FILE:zarc_record>)
  add_test(NAME renode_replay_ingestion
    COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/test_renode_reference.py $<TARGET_FILE:zarc_record>)
  add_test(NAME seeded_observation_epoch
    COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/test_seeded_epoch.py $<TARGET_FILE:zarc_seeded>)
  add_test(NAME incident_coordination
    COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/test_incident_coordination.py $<TARGET_FILE:zarc_record>)
  foreach(contract scoped_evidence reference_plant vss_mapping vss_plant fmi_reference observation_link component_exchange release_review_inputs service_lifecycle zonal_graph seeded_native workstream_inventory)
    add_test(NAME ${contract}_contract
      COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/test_${contract}.py)
  endforeach()
  if(CMAKE_SYSTEM_NAME STREQUAL "Linux")
    add_test(NAME host_measurement_contract
      COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/test_host_measurement.py $<TARGET_FILE:zarc_record>)
  endif()
  add_test(NAME requirements_structure
    COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tools/check_requirements.py)
endif()

foreach(target zarc zarc_demo zarc_record zarc_tests zarc_seeded zarc_codec_tests)
  if(TARGET ${target})
    if(MSVC)
      target_compile_options(${target} PRIVATE /W4 /WX)
    elseif(CMAKE_C_COMPILER_ID MATCHES "GNU|Clang")
      target_compile_options(${target} PRIVATE -Wall -Wextra -Wpedantic -Werror)
    endif()
  endif()
endforeach()
