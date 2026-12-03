# Third-party notices

First-party ZARC material retains its existing copyright and MIT license; see [LICENSE](LICENSE) and [AUTHORS.md](AUTHORS.md). Historical authorship and third-party notices remain available in the [published predecessor](https://github.com/zarc-labs/ZARC/blob/c0bd2c392af986df052a8f0bfbf2a965702c7801/THIRD_PARTY_NOTICES.md), including the former public-site assets and optional MDF provider. Those assets and tools are not bundled in the rewritten working tree.

Native Zephyr, compilers, CMake, Python and their dependencies are separately obtained. Their own license terms and notices apply. Any selected external tool, standard, runtime or library requires exact-version license review before distribution. No third-party specification text is reproduced, no product SBOM or legal clearance is asserted.

Optional offline MDF export uses the separately installed asammdf 8.8.26 package and its resolved dependencies. No provider source is bundled and it is not linked into the embedded runtime. Verify exact dependency licenses and distribution obligations before release. Reference CI records the resolved pip inventory; this is not a complete SBOM or license approval.

## Public documentation portal

The optional recorded browser viewer publishes the selected Three.js 0.180.0 JavaScript module closure under its package MIT license, retained beside the modules in the generated site. The original source is maintained by [Three.js](https://github.com/mrdoob/three.js/tree/r180). No unrelated examples or third-party decoder bundles are intentionally distributed. The site's generated WebAssembly module is built from ZARC's original portable C and its bridge, not a second implementation.

Markdown rendering uses separately installed markdown-it-py 3.0.0 (MIT) and mdurl 0.1.2 (MIT) at build time. Browser quality checks use separately installed Playwright 1.56.1 (Apache-2.0) and axe-core 4.10.3 (MPL-2.0); these test dependencies are not shipped with the portal. The exact upstream package notices apply. This inventory is not a complete SBOM or independent legal approval.
