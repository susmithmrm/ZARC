<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Seeded native execution candidate

The shared C generator is executed unchanged in the host and a separate Zephyr native_sim application. Three fixed seeds and four benign scenarios give 60 logical frames per run; two actual native runs must exactly match all host frames and the independently checked Python stimulus/output oracle. A separate application keeps the fixed reference recording and its oracle unchanged. Exact binary digests, source revision and Zephyr frozen manifest are retained. Tests reject incomplete, duplicate and post-completion recordings. This is deterministic virtual variation, not random coverage, QEMU/Renode seeded evidence, physical timing or formal qualification.
