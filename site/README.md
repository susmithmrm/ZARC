<!-- SPDX-License-Identifier: MIT -->
# Public engineering portal

The static portal renders tracked Markdown with local full-text search, links the 5.0.0 controlled requirements and exact approval record, joins the separate 2.0.0 candidate and implementation registers, publishes actual oracle-checked host recordings and host process measurements, and exposes the original portable C controller as an optional WebAssembly module. No physical or product qualification is claimed.

## Build locally (Linux)

Install Python 3.10+, CMake, C17 compiler, clang/lld with wasm32 support, Node.js and the pinned dependencies.

    python -m pip install -r site/requirements.txt
    cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
    cmake --build build --parallel
    clang --target=wasm32 -O2 -ffreestanding -nostdlib -Iinclude src/control.c site/wasm_bridge.c -Wl,--no-entry -Wl,--export=zarc_reset -Wl,--export=zarc_step -o build/controller.wasm
    npm --prefix lab/twin install --ignore-scripts --no-audit --no-fund
    python tools/build_portal.py --output build/pages --binary build/zarc_record --wasm build/controller.wasm --three lab/twin/node_modules/three
    python -m http.server 8760 --bind 127.0.0.1 --directory build/pages

Use a fresh output directory for each build; the generator rejects nonempty destinations to prevent stale evidence. Open http://127.0.0.1:8760. Optional build arguments may be omitted for a documentation-only build; unprovided evidence and the browser module must remain unavailable, never fabricated. The build must use a clean tracked checkout when recording actual evidence. The public twin replays same-revision recordings using the original viewer; its native live controls are hidden. For live execution run the existing local service with the built portal:

    python tools/live_reference.py build/zarc_record --scenario invalid --portal-dir build/pages

Open http://127.0.0.1:8766/portal/twin/?live=1 and select the running reference. The server requires matching source revision and preserves its read-only loopback boundary.

## Scope and publication

The portal retains source links pinned to the checkout, and a manifest of published artifact digests. Native virtual-provider evidence is not inferred from host results. Every main push requests a full publication: four existing virtual-provider workflows and the two-board build matrix execute concurrently. Pages reconciles the actual same-run artifacts through the existing canonical verifiers before deployment; a failed provider or build retains the previous site rather than publishing a misleading full result. Portal-related PRs exercise the same full path; other PRs run the faster host-only site checks. A manual workflow dispatch can explicitly choose the host-only preview. The full public twin includes recorded Zephyr native_sim as well as host scenarios. No board is flashed. The releases page renders historical published 1.1.0 documents from the pinned predecessor when that commit is available; a complete historical executable portal is not reconstructed.

The Pages workflow builds on PRs and publishes only from main, after browser checks. Automated checks are not a complete WCAG evaluation. Generated local links and fragment targets are checked; unresolved historical source fragments and external URLs are not automatically verified. A domain requires owner-approved registration and DNS; the existing project URL is retained.

The public package copies only the selected Three.js module closure and its license, validates generated links and fragments, and applies a 30 MB total package budget. The browser test checks actual GLB export, local live execution, filtering and selected accessibility rules. The generated sitemap covers the current documentation checkout. It is not a measured external search ranking or complete Lighthouse/WCAG assessment.
