# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
Feature: Portable thermal SIL observation contract
  Scenario Outline: Fixed logical replay
    Given the "<scenario>" native recorder scenario
    When I run the native recorder
    Then the demand is "<demand>" and the fault codes are "<faults>"
    Examples:
      | scenario  | demand             | faults     |
      | nominal   | 0,0,1000,1000,0     | 0,0,0,0,0 |
      | stale     | 0,0,1000,1000,1000  | 0,0,0,7,7 |
      | invalid   | 0,0,1000,1000,1000  | 0,0,0,3,3 |
      | duplicate | 0,0,1000,1000,1000  | 0,0,0,8,8 |
