<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Candidate stakeholder evidence register

ENG-029 candidate scope: `python3 tools/stakeholder_evidence_register.py` projects the three existing public candidate source tables from one exact Git commit and records the input SHA-256 digests. It retains group and role labels, regions, explicitly stated sector clues, source limitations, classified public evidence, linked aggregate needs and missing evidence. The linked aggregate need's documented or inferred status does not establish that group's private needs.

Report source dates only when one valid full date is present in the exact source title; otherwise emit null. No partner confirmations or assigned external owners are present in these inputs, and the report leaves both open. No source retrieval, interviews, pilot, authority, independent review or acceptance is performed by this command.
