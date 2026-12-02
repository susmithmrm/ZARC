<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Recorded 3D observation

The optional browser laboratory visualizes actual reference records without granting control authority. It uses Three.js 0.180.0 (MIT) with GLTFLoader/GLTFExporter, and a distinct Khronos gltf-validator 2.0.0-dev.3.10 consumer (Apache-2.0). Generic original geometry is illustrative, not calibrated or supplier-specific.

## Run locally

Build the C reference and generate a recording from the repository root:

    python tools/reference_lab.py build/zarc_record invalid lab/twin/record.json

In lab/twin:

    npm install --ignore-scripts --no-audit --no-fund
    python -m http.server 8766 --bind 127.0.0.1

Open http://127.0.0.1:8766 and select the recording. Generation changes show original logical time, raw quality, fault and simulated demand. No interpolation or inferred physical state is added. Unsafe integer precision is rejected; a table remains available without WebGL.

The bounded glTF 2.0/GLB subset supports self-contained triangles, one buffer and scene, no external resources, textures, animation or extensions. The browser test exercises actual C output, camera interaction, imports/exports and independent validator errors, and rejects invalid records and external URIs.

For actual paced C execution see [running observation](live-reference.md); for finite SSE replay see [recording stream](recording-stream.md). The [browser workflow](../.github/workflows/twin-browser.yml) exercises the paced producer locally as well. Direct dependencies are pinned; a reviewed checked-in transitive lock, geometry allocation, physical correlation, broader asset profiles, performance baselines and independent acceptance remain open. Local identities are declared, not authenticated. Use a trusted local machine or disposable CI. Review licenses before distribution.

Candidate trace: ZARC-ADOPT-046 / ZARC-VER-005.
