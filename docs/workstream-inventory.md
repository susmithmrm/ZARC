<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Parallel engineering assignment inventory

`python tools/workstream_inventory.py --lanes 30` creates exactly thirty disjoint planning lanes from the current canonical requirements and existing work packages. Each obligation retains its exact verification ID, scope, accountable role, acceptance statement, existing candidate paths and remaining gap. All obligations, including partially mapped rows, stay in the inventory. Lanes are balanced deterministically by unmapped count and row count, not estimated effort or semantic dependency closure. They must be reviewed before assigning work to separate branches; assign central trace/CI/document conflicts to one integration owner. Assignments are explicitly UNASSIGNED and agents_dispatched=0. The output is a CI artifact, not proof of any dispatched agent or accepted requirement.
