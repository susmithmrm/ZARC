<!-- SPDX-License-Identifier: MIT -->
# Public engineering portal

The static portal renders all tracked Markdown with local full-text search, joins the candidate requirements and implementation register, publishes actual oracle-checked host recordings and host process measurements, and exposes the original portable C controller as an optional WebAssembly module. No physical or product qualification is claimed.

## Build locally (Linux)

Install Python 3.10+, CMake, C17 compiler, clang/lld with wasm32 support, Node.js and the pinned dependencies.

    python -m pip install -r site/requirements.txt
    cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
    cmake --build build --parallel
    clang --target=wasm32 -O2 -ffreestanding -nostdlib -Iinclude src/control.c site/wasm_bridge.c -Wl,--no-entry -Wl,--export=zarc_reset -Wl,--export=zarc_step -o build/controller.wasm
    npm --prefix lab/twin install --ignore-scripts --no-audit --no-fund
    python tools/build_portal.py --output build/pages --binary build/zarc_record --wasm build/controller.wasm --three lab/twin/node_modules/three
    python -m http.server 8760 --bind 127.0.0.1 --directory build/pages

Open http://127.0.0.1:8760. Optional build arguments may be omitted for a documentation-only build; unprovided evidence and the browser module must remain unavailable, never fabricated. The build must use a clean tracked checkout when recording actual evidence. The public twin replays same-revision recordings using the original viewer; its native live controls are hidden. For live execution run the existing local service and use its own loopback viewer.

## Scope and publication

The portal retains source links pinned to the checkout, and a manifest of published artifact digests. Native virtual-provider evidence is not inferred from host results. Provider reports are accessible through the original workflows; automatic verified ingestion of same-revision external workflow artifacts is a further integration gate. The releases page links tagged source history; independently hosted historical site snapshots are not yet produced.

The Pages workflow builds on PRs and publishes only from main, after browser checks. Automated checks are not a complete WCAG evaluation. Historical Markdown fragment and external URL validation remains limited. A domain requires owner-approved registration and DNS; the existing project URL is retained.
