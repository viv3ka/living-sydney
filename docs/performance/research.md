# Research notes for the performance plan

Surveyed 24 December 2026. "Unverified" marks a claim no source was read for.

## Loading
- meshoptimizer: vertex codec 2 to 4x over quantised data and 3 to 6 GB/s native decode, index codec about 1 byte a triangle, with zstd or LZ4 recommended on top (https://github.com/zeux/meshoptimizer); about 1 GB/s in wasm with SIMD (https://github.com/KhronosGroup/glTF/pull/1830); v1.0 made vertex codec v1 the default (https://zeux.io/2025/12/09/meshoptimizer-v1/). Meshlets and cluster LOD need mesh shaders, which WebGL 2 lacks.
- Draco decodes 10 to 50x slower than meshoptimizer in its author's own old comparison (https://gist.github.com/zeux/b48678a44944187c16f55ad6cca45e78).
- `Content-Encoding: zstd`: Chrome 123+, Firefox 126+, Safari 26 partly (https://caniuse.com/zstd). Shared dictionaries are Chromium only.
- `fetch` priority: Chrome 102+, Safari 17.2+, Firefox (https://web.dev/articles/fetch-priority); servers honour it unevenly (https://irtf.org/anrw/2024/slides-120-anrw-02.pdf). Our own queue order and aborting stale requests matter more.
- PMTiles-like archives: at most two cacheable directory requests, clustered reads (https://docs.protomaps.com/pmtiles/). A range response cannot carry per-tile `Content-Encoding`, so compression must be inside the tile.
- Cesium's loading defaults are the reference for coarse-first: screen-space error 16, foveated loading from the screen's centre, `cullRequestsWhileMoving`, `progressiveResolutionHeightFraction` 0.3 (https://cesium.com/docs/cesiumjs-ref-doc/Cesium3DTileset.html).

## Shader compile and upload
- `KHR_parallel_shader_compile` is on 75.5% of WebGL 2 sessions (https://web3dsurvey.com/webgl2). three.js `compileAsync` polls it (https://github.com/mrdoob/three.js/pull/19752). A 2023 WebKit bug had the Metal backend expose it and still block on link (https://bugs.webkit.org/show_bug.cgi?id=251514); whether fixed is unverified.
- Status queries such as `getProgramParameter` force a wait (https://www.khronos.org/webgl/public-mailing-list/public_webgl/1904/msg00036.php). Keep `getError`, `readPixels` and `finish` out of the frame (https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices).
- D3D and Metal defer some work to a program's first draw, so a warm-up should draw with each program (unverified).

## Draw calls and CPU
- `BatchedMesh` needs `WEBGL_multi_draw` (93% of sessions, absent in Firefox). One report has it at 20 fps against 60 for plain meshes (https://discourse.threejs.org/t/significant-performance-drop-and-high-cpu-usage-with-batchedmesh/67324).
- `WebGPURenderer` does not take `ShaderMaterial` (https://threejs.org/manual/en/webgpurenderer); at r183 it measured twice the CPU time and 5 to 10x the first frame of `WebGLRenderer` on 4,000 meshes (https://discourse.threejs.org/t/webgpurenderer-2x-slower-cpu-and-5-10x-slower-first-frame-than-webglrenderer-on-many-mesh-scenes-r183-same-on-both-backends/91904). WebGPU's availability: https://github.com/gpuweb/gpuweb/wiki/Implementation-Status

## GPU
- Depth prepass: Arm advises against it on Mali; `discard` disables Forward Pixel Kill (https://developer.arm.com/community/arm-community-blogs/b/mobile-graphics-and-gaming-blog/posts/hidden-surface-graphics-removal-methods-in-mali-gpus). Front-to-back opaque order is free everywhere.
- MSAA in WebGL 2 has no implicit resolve, so samples leave tile memory; depth resolves can fall back to the CPU in ANGLE (https://groups.google.com/g/webgl-dev-list/c/iwIYWPPJwoQ). No mobile figures found.
- FSR 1 (EASU and RCAS) has WebGL ports (https://discourse.threejs.org/t/integrated-fsr-as-post-processing-pass/66828). Temporal upscaling needs motion vectors; no WebGL 2 reference found.
- XeGTAO: 0.56 ms at 1080p on an RTX 2060, 2.39 ms on Intel Xe, full resolution (https://github.com/GameTechDev/XeGTAO).
- Octahedral impostors: a three.js demo draws 200,000 trees; overdraw is its open problem (https://discourse.threejs.org/t/a-forest-of-octahedral-impostors/85735).
- ANGLE's Metal backend converts attributes on the CPU when the offset is not a multiple of 4 (https://android.googlesource.com/platform/external/angle/+/fedb85b707).
- `EXT_color_buffer_half_float` on 92.7% of sessions, `EXT_color_buffer_float` on 99.97% (https://web3dsurvey.com/webgl2).

## Pacing and measurement
- `EXT_disjoint_timer_query_webgl2`: 65% of sessions, in effect Chromium only (https://web3dsurvey.com/webgl2, https://bugzilla.mozilla.org/show_bug.cgi?id=1328882).
- Safari caps `requestAnimationFrame` at 60 on 120 Hz displays by default (https://bugs.webkit.org/show_bug.cgi?id=173434); Chrome follows the display.
- A resolution controller should step up only after sustained headroom and probe whether fill is the limit at all (https://discourse.threejs.org/t/adaptive-pixel-ratio-on-phones-step-up-only-what-the-device-sustains/96534).
- Headless Chrome with a real GPU needs `--enable-gpu` (https://chromium.googlesource.com/chromium/src.git/+/lkgr/docs/gpu/using-gpu-hardware-in-headless-chrome.md); one report has headless 25x slower than headed on macOS, so timings are taken headed.

Not verified: anything particular to three.js r186 or r187; Caddy's HTTP/3 and zstd behaviour as we run it; first-frame strategies of MapLibre, deck.gl and Google's tiles.
