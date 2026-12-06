# Cinematic look for the blocky Three.js world on CPU rendering (SwiftShader), with measured costs

How to read this file:
- **Measured** numbers come from my own benchmarks, run on 2026-12-06 in this session's container. The setup was:
  - 4 vCPU Intel Xeon @ 2.10 GHz, 15 GB RAM.
  - Chrome for Testing 158.0.8127.36 at `/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`, with `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader`.
  - Three.js 0.170.0 from `engine3d/node_modules`.
  - A scratch copy of `engine3d/world.js`. The only change was to expose internals (`window.__B`) and allow a render hook; no repo file was modified.
  - The street episode timeline `build/0012/timeline_en.json`; the apartment timeline `build/0011` was used once for throughput.
- **Sampling.** Single-process figures are means over 8–10 frames spread over the episode. Each frame is rendered and then synced with a 1-pixel `readPixels`. Micro-benchmarks are the median of 9–15 repeats on one fixed frame (t = 20 s).
- **Noise.** Run-to-run noise in this VM is about ±30 ms per frame (the same frame varied 389–704 ms in one run). Treat differences under about 30 ms as noise.
- **Source labels.** Benchmark scripts were in the session scratchpad, which may be cleared: `bench.mjs`, `c1…c8.mjs`, `micro*.mjs`, `lean.js`, `worker.mjs`. They are cited below as "[own benchmark]". Everything labelled **estimate** was not measured.
- **Stills** for visual A/B were written to `/tmp/claude-0/-home-user-auto-shorts/d2a60571-2996-540c-bd2b-49bdbf34310e/scratchpad/`, also temporary:
  - `stills/*.jpg`
  - contact sheets `cmp_t20.jpg`, `cmp_t45.jpg` and `cmp2.jpg`
  - anti-aliasing crop `crop_t20.jpg`

The earlier note `research_notes/Melhorias de qualidade Bix e Brutus/animation_3d_techniques.md` §5 gave **estimated** costs for wrap or toon shading, rim, fake AO, SSAO and bloom. This file measures those estimates and adds the pipeline-level findings. It does not repeat the shading-theory sources from that note.

---

## 1. Where the frame time goes today (baseline profile) and the GitHub Actions anomaly

### Takeaway
On this 4-vCPU box the current pipeline costs about **470–540 ms per frame** in one process. About 4 parallel workers give about **0.15–0.18 s per frame** of aggregate throughput. The two biggest costs are not "look" features:
- the r170 soft-shadow filter, 16–17 shadow-map taps per pixel, about **130–150 ms**;
- the BokehPass, about **190 ms**, because it re-renders the whole scene for depth and runs 13 taps on half-float targets.

The pipeline also has **no effective anti-aliasing**: the EffectComposer's targets are not MSAA. Separately, the GitHub Actions log shows the 3D phase running about **7–8× slower** than here. That gap is the single largest render-time lever, and it should be diagnosed before any look work.

### Cited Findings
- **Measured: breakdown on the street set, single process, per frame.**

  | Configuration | Time |
  |---|---|
  | Full pipeline with JPEG encode | 522 ms |
  | Full pipeline without encode | 465–485 ms |
  | Scene render only (canvas, MSAA, PCFSoft 2048 shadows) | 280–300 ms |
  | Same, without shadows | 146 ms |
  | Same, without shadows and without outlines | 108 ms |

  With outlines the frame has 113 draw calls and 1,156 triangles; without them, 65 calls and 580 triangles. So the inverted-hull outlines cost about +38 ms. — [own benchmark c1/micro]
- **Measured: isolated post passes at 1080×1920** (median of 15).

  | Pass | Time |
  |---|---|
  | BokehPass total | 190 ms |
  | Depth re-render inside BokehPass | 43 ms |
  | OutputPass (ACES + sRGB) | 33 ms |
  | Current grade pass | 36 ms |
  | 1-tap copy, 8-bit target | 15.6 ms |
  | 1-tap copy, half-float target | 21.9 ms |
  | `toDataURL('image/jpeg', 0.92)` | about 20 ms |
  | `readPixels` of the full frame | 5.4 ms |

  — [own benchmark micro]
- **Measured: render-target format.** Switching the composer's two targets from HalfFloat to UnsignedByte cut the full pipeline from about 465 to about 393 ms. Storing linear HDR in 8 bits before OutputPass risks banding in dark areas, so this is not a free fix. Section 6 gives a better route. — [own benchmark c2]
- **Source: `EffectComposer` render targets.** In r170 the composer creates its render targets as `new WebGLRenderTarget(w, h, { type: HalfFloatType })` with no `samples`. So the canvas `antialias: true` does not apply to anything the composer draws.
  - **Measured:** a 1:1 crop shows visible stair-stepping on the outlines in the current output. The lean pipeline in section 6 removes it (`crop_t20.jpg`).
  - — [three.js r170 EffectComposer.js](https://github.com/mrdoob/three.js/blob/r170/examples/jsm/postprocessing/EffectComposer.js); [own benchmark stills]
- **Source: tone mapping and colour space.** These are applied only when rendering to the default framebuffer (`currentRenderTarget === null`, or an XR target). Otherwise the output is linear. — [three.js r170 WebGLPrograms.js](https://github.com/mrdoob/three.js/blob/r170/src/renderers/webgl/WebGLPrograms.js)
- **Measured: throughput with 4 parallel Chromium workers.** Each worker rendered 40 frames with JPEG encode; wall time includes about 3 s of browser start-up.

  | Run | Wall time | Per frame (aggregate) |
  |---|---|---|
  | Street, current pipeline | 28.8 s for 160 frames | about 0.18 s |
  | Apartment, current pipeline | 27.8 s | — |

  Per worker, the apartment took about 24 s per 40 frames, i.e. about 0.6 s per frame. Running 4 processes gives about 2.8× the single-process rate, not 4×, because SwiftShader already multithreads inside one process. — [own benchmark worker.mjs]
- **Source: GitHub Actions run 47570277475** (2026-12-05, EN, 1,845 frames).
  - The `make_video.py` log printed `frame 0/1845` at 21:18:08 and `frame 900/1845` at 21:54:39, about 150 frames per 6 minutes. The remaining frames then streamed out in about 2 minutes.
  - So all 4 chunks rendered in parallel in about 37 minutes: about 4.8 s per frame per worker, or about 1.2 s per frame aggregate.
  - The PT job's Render step took 58 minutes.
  - The workflow sets `CHROME_PATH=/usr/bin/google-chrome` (the runner's Google Chrome), not the Playwright Chromium used here.

  — `gh run view 47570277475 --log` (repo Actions log)
- **Source: SwiftShader background.**
  - SwiftShader is a CPU renderer built on JIT code generation (Reactor, compiled by LLVM or Subzero) and parallel processing.
  - Chrome deprecated the automatic WebGL fallback to SwiftShader starting with Chrome 130, so it now requires `--enable-unsafe-swiftshader`.
  - `--use-gl=angle --use-angle=swiftshader` selects SwANGLE.

  — [Chromium docs: Using Chromium with SwiftShader](https://chromium.googlesource.com/chromium/src/+/da170c2267b2201954efe1c8fa5d2d89ab09f7bf/docs/gpu/swiftshader.md); [Google blog: SwiftShader open source](https://developers.googleblog.com/en/universal-rendering-with-swiftshader-now-open-source); [blink-dev: Intent to Remove SwiftShader Fallback](https://groups.google.com/a/chromium.org/g/blink-dev/c/yhFguWS_3pM)

### Inferences
- **The GitHub slowdown is the biggest opportunity.** An 85-minute day (about 40 + 58 minutes of Render steps for two languages) is dominated by a 3D phase that runs about 7–8× slower than this container on similar 4-vCPU hardware. Likely causes, untested:
  - Google Chrome stable behaving differently from Chrome for Testing: a different GL backend, or a SwiftShader JIT difference.
  - Oversubscription: 4 workers, each with SwiftShader worker threads, plus Python and ffmpeg on 4 vCPU.
  - The engine at that commit being heavier.

  **Verification:**
  1. In CI, log `gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)` and per-frame milliseconds.
  2. Run the same 40-frame `worker.mjs` benchmark on the runner with `CHROME_PATH` set to Playwright's Chromium (`npx playwright install chromium`, or the cached `chromium-headless-shell`).
  3. Repeat with `RENDER_WORKERS` set to 1, 2 and 4.

  Fixing this could plausibly cut GitHub time by several times. This is an estimate.
- Every look upgrade below should be judged against the per-frame budget of the current pipeline. The pipeline changes in section 6 save about 30 % of wall time, which buys room for the look features.

### Gaps
- I could not run on a GitHub runner. The cause of the 7–8× gap is unverified. The run also predates the current commit; I don't know whether the engine at that commit had the same feature set.

---

## 2. The "8 steps" Blender recipe (model, base colour, texture, shading, lighting, fog, rain, post) translated to Three.js, ranked by visual jump per millisecond

### Takeaway
The best ratio comes from four steps that cost almost nothing on the CPU:
- **lighting design** (time-of-day presets with warm key, cool fill and rim);
- **fog**: measured free;
- **post colour grade with grain**, folded into one pass;
- **bloom on emissive windows and lamps** at quarter resolution.

The steps that cost real milliseconds are textures on large surfaces (+20–70 ms), bevels (+54 ms), real shadows (+150 ms in r170 soft PCF) and depth of field (+190 ms as implemented). All four can be made cheaper.

### Cited Findings
- **Stylised-environment breakdowns: lighting and fog.**
  - The common lighting recipe is a directional light, a skylight and exponential height fog.
  - Fog settings are matched to the concept for mood; some artists also add a low box of ground fog under about 1 m.
  - Post-processing is usually basic colour correction plus bloom, sometimes sharpening and a slight saturation lift.

  — [80.lv: stylized fantasy town](https://80.lv/articles/making-a-stylized-fantasy-town-in-blender-substance-3d-unreal-engine); [80.lv: cozy stylized house UE5](https://80.lv/articles/designing-a-cozy-stylized-house-in-blender-unreal-engine-5); [80.lv: whimsical 2D town into 3D](https://80.lv/articles/turning-whimsical-2d-town-into-cozy-3d-world) (search-result summaries)
- **Measured: approximate cost of each step on our street frame (1080×1920).**

  | Step | Change | Cost |
  |---|---|---|
  | (1) Model | Bevels: all 132 set boxes swapped to `RoundedBoxGeometry(seg 2)`, triangles 1,156 → 16,420 | **+54 ms** |
  | (2) Base colour | Per-instance colour on InstancedMesh, or vertex colours | free (vertex colours measured 74.5 vs 78 ms for a full-screen fill) |
  | (3) Texture | Map on a full-screen fill (256/1024 px) | +20–33 ms |
  | (3) Texture | Map at 2048 px | **+71 ms** (cache misses) |
  | (4) Shading | MeshStandard → Lambert / Toon / Phong (world) | about −36 / −6 / +45 ms (noise ±30) |
  | (5) Lighting | Each extra non-shadow PointLight | about +7–11 ms |
  | (5) Lighting | Current soft shadows | about +150 ms |
  | (6) Fog | `Fog` or `FogExp2` | about 0 ms |
  | (7) Rain | 1,500 line streaks | about 0 ms |
  | (7) Rain | 800 instanced alpha quads | +16 ms |
  | (8) Post | Grade, vignette, grain and 3-tap chromatic aberration as one pass | 31 ms in total, same as the current grade alone |
  | (8) Post | Bloom: stock UnrealBloomPass / quarter-res chain | 101 / 41 ms |
  | (8) Post | Bloom: custom quarter-res inside the lean pipeline | about +10–20 ms end-to-end |

  — [own benchmark micro2, micro3, c4, c7]
- **Measured: golden-hour preset.** It combined:
  - a low warm sun, `0xffa860` at intensity 3.4, from the front-right at a low elevation;
  - a cool hemisphere fill;
  - a strong warm rim;
  - `Fog(0xf2c49a, 9, 34)`;
  - emissives ×1.6, bloom 0.55, grain 0.035, split-tone warm 1.0.

  It produced the strongest "cinematic" change in the A/B stills: long shadows, warm/cool contrast and glowing windows (`cmp2.jpg`). Cost was 360–403 ms per frame against 334 ms for the same pipeline without the look; the difference is mostly bloom plus noise. — [own benchmark c7/c8]

### Inferences
Ranking by visual jump per millisecond:
1. Lighting presets with a warm/cool split and a strong rim (0–10 ms).
2. Fog with a set-matched colour (0 ms).
3. Grade with split-toning, vignette and grain folded into the existing grade pass (0 ms extra).
4. Emissive windows, signs and lamps plus quarter-res bloom (+10–40 ms).
5. Rain as `LineSegments` plus wet-floor material tweaks: darker albedo, lower roughness (0–16 ms).
6. Small 256–512 px canvas textures only where the camera looks (+20–30 ms per full-screen layer).
7. Bevels only on hero props and characters, never on the whole set (+54 ms set-wide).

Real SSAO and full-resolution bloom are not worth it.

### Gaps
- I did not find or view the specific viral reel; the steps were taken from the assignment text. No source covered rain or film grain in a Blender stylised pipeline.

---

## 3. Lighting: key/fill/rim, hemisphere, time-of-day presets, shadow cost, baked AO, contact shadows

### Takeaway
Light **count and colour are nearly free** on SwiftShader; **shadow filtering is not**. r170's `PCFShadowMap` takes 17 taps and `PCFSoftShadowMap` 16, each tap unpacking RGBA depth. Replacing the PCF branch with a **4-tap PCF** via `ShaderChunk` cut the full frame by about **120 ms** with similar-looking soft edges. Shadow-map *size* barely matters. Static-set AO should be **baked into vertex colours**, which measured free.

### Cited Findings
- **Source: r170 shadow filter taps.**
  - `getShadow()` in r170 sums **17** `texture2DCompare` taps for `SHADOWMAP_TYPE_PCF`.
  - It uses **16** taps (with bilinear `mix`) for `PCF_SOFT`.
  - `BasicShadowMap` uses 1 tap.
  - Each tap is `step(compare, unpackRGBAToDepth(texture2D(...)))`.

  — [three.js r170 shadowmap_pars_fragment.glsl.js](https://github.com/mrdoob/three.js/blob/r170/src/renderers/shaders/ShaderChunk/shadowmap_pars_fragment.glsl.js)
- **Community consensus on shadow types.** Basic is the cheapest, using one comparison and giving hard, blocky edges. PCFSoft is the most expensive PCF variant. `radius` has no effect on PCFSoft. Limiting shadow-casting lights and map size helps. These are qualitative claims with no benchmarks. — [discourse.threejs.org: optimize shadow rendering](https://discourse.threejs.org/t/how-to-optimize-shadow-rendering-in-three-js-for-better-performance/64681); [salivity: PCF vs PCFSoft](https://salivity.github.io/three.js/article/pcfshadowmap-vs-pcfsoftshadowmap-in-three-js); [salivity: VSM vs PCFSoft](https://salivity.github.io/three.js/article/vsmshadowmap-vs-pcfsoftshadowmap-in-three-js)
- **Measured: render-only frame (canvas, MSAA) by shadow type and size.**

  | Shadow type | Frame time |
  |---|---|
  | PCFSoft 2048 | 279–306 ms |
  | PCFSoft 1024 | 260 ms |
  | PCF 2048 / 1024 | 309 / 284 ms |
  | **Basic 2048 / 1024** | **162 / 150 ms** |
  | VSM 1024 | 223 ms |
  | No shadows | 145 ms |

  So filtering, not map size, is the cost. — [own benchmark c3]
- **Measured: casters and receivers.**

  | Change (PCFSoft 2048) | Frame time |
  |---|---|
  | Starting point | 306 ms |
  | Only characters cast | 264 ms |
  | Set casts, map frozen (`shadowMap.autoUpdate=false`) | 233 ms |
  | Only floor and characters receive | 204 ms |
  | Basic shadows with only the floor receiving | 163 ms |
  | No shadows | 145 ms |

  The frozen-map saving (−70 ms) looks larger than the Basic result implies for the map pass (Basic including map update is only about +18 ms over no shadows). Treat the map-pass cost as uncertain, somewhere between 20 and 70 ms. — [own benchmark c3b]
- **Measured: 4-tap PCF patch inside the lean pipeline** (patch below). Frame time went from 460 to 334 ms. Also receiving only on the floor and characters, with tall set pieces opted out, brought it to 300 ms. Visually the soft edge is very close to PCFSoft (`stills/C_*` vs `stills/B_*`). — [own benchmark c7]

  ```js
  // before any material compiles; then renderer.shadowMap.type = THREE.PCFShadowMap; sun.shadow.radius = 1.5
  THREE.ShaderChunk.shadowmap_pars_fragment = THREE.ShaderChunk.shadowmap_pars_fragment.replace(
    /#if defined\( SHADOWMAP_TYPE_PCF \)[\s\S]*?#elif defined\( SHADOWMAP_TYPE_PCF_SOFT \)/,
    `#if defined( SHADOWMAP_TYPE_PCF )
      vec2 ts = shadowRadius * 0.75 / shadowMapSize;
      shadow = 0.25 * ( texture2DCompare( shadowMap, shadowCoord.xy + vec2(-ts.x,-ts.y), shadowCoord.z ) +
        texture2DCompare( shadowMap, shadowCoord.xy + vec2( ts.x,-ts.y), shadowCoord.z ) +
        texture2DCompare( shadowMap, shadowCoord.xy + vec2(-ts.x, ts.y), shadowCoord.z ) +
        texture2DCompare( shadowMap, shadowCoord.xy + vec2( ts.x, ts.y), shadowCoord.z ) );
    #elif defined( SHADOWMAP_TYPE_PCF_SOFT )`);
  ```

  The program cache is keyed by material parameters, not by chunk text, so the patch must run before first compile, or the shadow type must change to force new programs. Here the type changes from PCFSoft to PCF.
- **Measured: extra lights.**
  - Removing the fill PointLight and the rim DirectionalLight saved only about 20–30 ms in total.
  - Adding 4 PointLights added about 27 ms.
  - A camera-attached PointLight (for night-time face readability) added about 11 ms.

  — [own benchmark c4, micro3]
- **Measured: night preset.** With a dim blue moon `DirectionalLight`, a warm lamp `PointLight` (intensity 14, distance 9) and emissives ×3, faces turned away from the lamp went nearly black (`stills/G2_night_t20.jpg`). Night needs a dedicated soft key on the characters. — [own benchmark c8]
- **Measured: vertex colours on `MeshStandardMaterial`** (the basis for baked AO) cost nothing measurable: 74.5 vs 78.1 ms on a full-screen fill. — [own benchmark micro2]

### Inferences
- **Do now: 4-tap PCF shadows.** Patch the chunk and set `PCFShadowMap`, `mapSize` 1024–2048 and `radius` 1–1.5. Keep set walls and back-wall props as non-receivers where their shadows are not visible. Saves about 120–160 ms per frame (measured).
- **Time-of-day presets** as data per episode: `{sky, fog, sun colour/intensity/direction, hemi sky/ground, rim colour, emissive multiplier, bloom, grade}`. Suggested values from the tested stills:
  - **Day:** current lights, `Fog(0xcfe6ff, 12, 45)`, bloom 0.25, grain 0.025, mild warm split-tone.
  - **Golden hour:** the values in section 2. This was the best-looking still.
  - **Night:** a blue moon from the camera side, warm lamp pools, emissive windows ×3, bloom 0.9 and vignette 0.35. Add a camera-relative soft key on the characters (a PointLight or a second DirectionalLight with no shadow), +11 ms measured. Faces read badly without it.
- **Baked vertex-colour AO for the static town.** Do this once per episode at set build time, costing 0 ms per frame (estimate, based on the vertex-colour measurement).
  - For each set-box vertex, ray-cast a handful of hemisphere directions against the set (or use cheap heuristics: darken by height near the floor, and near walls and inner corners).
  - Write the result to a `color` attribute and set `vertexColors: true`.
  - The geometry must be non-shared and non-indexed per box. BoxGeometry has 24 vertices, so the gradient runs across each face.
- **Contact shadows.** A transparent plane under each character and big prop, carrying a 64–128 px radial-gradient texture, costs about the same as a few alpha quads, i.e. well under 16 ms (estimate based on the rain-quad measurement). That is far cheaper than a drei-style contact-shadow render. Such a render would need an extra depth render plus blurs, at least 15.6 ms for the quarter-res depth render alone (measured) plus blur passes (estimate 20–30 ms in total).
- **Lightmaps.** Probably unnecessary for box sets. Vertex-colour AO plus one real sun shadow covers it.

### Gaps
- Not measured: vertex-AO baking time on the CPU; the visual quality of heuristic vs ray-cast AO; VSM at 2048 with blur.
- Not tested: shadow acne. The striped artifact on Bix's hair in both baseline and lean stills suggests the bias needs tuning (`normalBias` about 0.02).

---

## 4. Materials and textures: Toon vs Lambert vs Standard, canvas textures, per-instance colour, bevels

### Takeaway
On SwiftShader, **texture fetches dominate over ALU**:
- MeshToon, which fetches its gradient map, was slower than MeshStandard on a full-screen fill.
- Lambert is the cheapest lit material.
- Big textures (2048 px) cost noticeably more than 256–1024 px.

So the stylised look should come from **colour (vertex or instance colour, flat palettes) plus lighting and grade**. Use small mipmapped canvas textures only on surfaces that need detail, such as signs, brick or tile.

### Cited Findings
- **Measured: full-screen fill** (40 big boxes plus a floor, 1080×1920, 1 directional and 1 hemisphere light, no shadows).

  | Material | Time |
  |---|---|
  | Basic | 64.6 ms |
  | Lambert | 68.0 ms |
  | Standard | 78.1 ms |
  | Phong | 84.0 ms |
  | Toon with a 3-band gradientMap | 93.8 ms |
  | Standard + vertexColors | 74.5 ms |
  | Standard + map 256 px | 110.8 ms |
  | Standard + map 1024 px | 97.6 ms |
  | Standard + map 2048 px | 149.4 ms |
  | Lambert + map 1024 px | 102.1 ms |

  — [own benchmark micro2]
- **Measured: the real street frame with every MeshStandard swapped**, PCFSoft shadows on.

  | Material | Time |
  |---|---|
  | Standard | 298 ms |
  | Lambert | 262 ms |
  | Toon | 292 ms |
  | Phong | 343 ms |
  | Basic (also drops shadow sampling) | 110 ms |

  — [own benchmark c4]
- **Source: MeshToonMaterial** needs `NearestFilter` on the gradientMap for hard bands. The prior note covered this; I confirmed it in the implementation. — [prior note §5](../Melhorias%20de%20qualidade%20Bix%20e%20Brutus/animation_3d_techniques.md)
- **Measured: per-instance colour.** `InstancedMesh.setColorAt` with 100–2,000 instances cost the same as separate meshes. — [own benchmark micro2]
- **Measured: bevels.** RoundedBoxGeometry (segments 2) on all 132 set meshes added 54 ms per frame (triangles 1,156 → 16,420). — [own benchmark micro3]
- **Source:** the RoundedBoxGeometry addon ships with r170 at `three/addons/geometries/RoundedBoxGeometry.js`. — [three.js r170 examples/jsm/geometries](https://github.com/mrdoob/three.js/tree/r170/examples/jsm/geometries)

### Inferences
- **Keep MeshStandard, or switch sets to MeshLambert.** Lambert measured about −10 % on the full frame, within noise to slightly better. Get a toon look via `onBeforeCompile` with a ramp computed in ALU (smoothstep bands on NdotL) rather than a gradient texture. That is an estimate: ALU is cheaper than a fetch on SwiftShader, consistent with the Toon result above.
- **Canvas textures** (bricks, tiles, asphalt, wood, signage):
  - Use 256–512 px with mipmaps (the default) and repeat them.
  - Avoid 2048 (measured +50 ms over 1024 on a full-screen layer).
  - Use one atlas per set to keep cache locality (estimate).
  - Bake "grime" gradients into vertex colours instead of texture layers.
  - Signs are fine because they cover small screen areas.
- **Colour variation per building or window:** `InstancedMesh.setColorAt` or vertex colours. Free.
- **Bevels:** characters and a few hero props only, or fake them. Fakes include a 1–2 px lighter edge line baked into the canvas texture, or the existing outline. Set-wide RoundedBox is +54 ms.

### Gaps
- I did not compare an ALU toon ramp against the gradientMap toon directly. The ALU advantage is inferred from the fetch-vs-ALU pattern.

---

## 5. Atmosphere and post: fog, height fog, bloom, LUT, vignette, grain, chromatic aberration — what each pass costs at 1080×1920

### Takeaway
At 1080×1920 on SwiftShader, every full-screen pass costs **at least about 15 ms** just to read and write 2 M pixels, plus about **6–8 ms per extra texture tap**. A 13-tap pass costs 108 ms at full resolution but **28 ms at half resolution**.

So:
- merge all per-pixel grading (curves, split-tone, LUT, vignette, grain, chromatic aberration) into **one** final pass;
- run anything blurry (bloom, DoF blur) at **half or quarter resolution**.

Fog is free.

### Cited Findings
- **Measured: isolated passes** (8-bit, 1080×1920, median of 15).

  | Pass | Time |
  |---|---|
  | 1-tap copy | 15.6 ms |
  | 1-tap copy, half res | 4.5 ms |
  | 1-tap copy, quarter res | 1.5 ms |
  | 5-tap | 49.5 ms |
  | 13-tap, full res | 108.4 ms |
  | 13-tap, half res | 28.3 ms |
  | Current grade (saturation, contrast, vignette) | 36.1 ms |
  | Grade + vignette + hash grain + 3-tap chromatic aberration in one shader | 31.1 ms |
  | LUTPass (32³ Data3DTexture) | 38.2 ms |
  | OutputPass | 33.3 ms |
  | UnrealBloomPass (stock, chain starts at half res, 5 mips) | 100.6 ms |
  | UnrealBloomPass with `setSize(540, 960)` (quarter chain) | 41.3 ms |

  — [own benchmark micro]
- **Measured: whole-pipeline additions** (single process; noisy, ±40 ms):
  - stock UnrealBloom about +55–78 ms;
  - quarter-res Unreal about +0–30 ms;
  - LUTPass as an extra pass about +30–50 ms;
  - grain merged into the grade about 0 ms.

  — [own benchmark c5]
- **Measured: fog.** `Fog` and `FogExp2` added 0 ms within noise, both on the street frame and on a full-screen fill (77.4 vs 78.1 ms). — [own benchmark c4, micro2]
- **Source: UnrealBloomPass sizing.** In r170, `setSize(w, h)` sets the bright target to `w/2 × h/2` and halves again for each mip. Calling `setSize` with a smaller size moves the whole chain down. — [three.js r170 UnrealBloomPass.js](https://github.com/mrdoob/three.js/blob/r170/examples/jsm/postprocessing/UnrealBloomPass.js)
- **Source: pmndrs `postprocessing` `EffectPass`** automatically merges a combination of effects into a single full-screen shader pass. This minimises render operations and avoids the cost of chaining passes. The maintainers give no benchmark numbers. — [pmndrs/postprocessing README](https://github.com/pmndrs/postprocessing); [pmndrs manual](https://pmndrs.github.io/postprocessing/manual); [issue #82](https://github.com/pmndrs/postprocessing/issues/82)
- **Source: available r170 addons.** `LUTPass` plus the `LUTCubeLoader`, `LUT3dlLoader` and `LUTImageLoader` loaders ship with r170, as do `FilmPass`, `SMAAPass` and `GTAOPass`. — [three.js r170 examples/jsm/postprocessing](https://github.com/mrdoob/three.js/tree/r170/examples/jsm/postprocessing)

### Inferences
- **Colour grading.** Do not add LUTPass as a separate pass (+38 ms). Either:
  - put a 3D LUT lookup (`texture(lut3D, c.rgb)`, one extra fetch, estimate +6–8 ms) inside the final grade shader; or
  - write analytic curves: lift/gamma/gain plus split-toning (`c += warm * vec3(0.06, 0.01, -0.05) * (luma - 0.35)`, used in the tested presets).

  The LUT route lets the "look" be authored in any photo app and loaded with `LUTCubeLoader`.
- **Vignette, film grain and chromatic aberration:** fold into the same final pass (measured: same cost as the current grade). Keep chromatic aberration subtle (0.0015 UV) or only on impact frames.
- **Bloom:** custom bright-pass straight to quarter res (270×480), two separable 5-tap blurs at quarter res, added in the final pass. End-to-end it was about +10–30 ms in the lean pipeline. Emissive windows, signs, lamps and the ATM screen then glow without full-res cost.
- **Height fog:** patch `fog_fragment` via `onBeforeCompile` to multiply `fogFactor` by `exp(-max(vWorldY - h0, 0.0) * k)`. This needs a world-position varying. It is ALU-only, so expect about 0–5 ms (estimate). It gives the "ground mist" layer the 80.lv breakdowns use.
- **Fog colour:** set per preset and match the sky or background colour. Distant buildings then dissolve into the sky, which also hides the edge of the world for the town.

### Gaps
- Not measured: SMAA or FXAA cost.
- Not tested: pmndrs `postprocessing` itself (a v6/v7 dependency). Our custom single final pass achieves the same merge without the dependency.

---

## 6. Render-time tricks: the "lean" pipeline, lower internal resolution, reuse, twos

### Takeaway
Measured best change, with the same look plus real MSAA. Restructure the pipeline as:
1. render the scene **directly to the canvas** (MSAA, ACES and sRGB applied by the renderer);
2. `copyFramebufferToTexture`;
3. a **quarter-res depth** render;
4. a **half-res** 13-tap bokeh;
5. quarter-res bloom;
6. **one** full-res final pass doing DoF mix, bloom add, grade, vignette and grain;

and combine it with **4-tap PCF**.

Single-process frame time fell from **517 to 334 ms (−35 %)**. 4-worker throughput fell from **28.8 to 21.0 s per 160 frames (−27 %)**. With the day look (fog, bloom, grain) it was 19.8 s.

Lower internal resolution is the next big lever: scene cost at 720×1280 is about half of 1080×1920.

### Cited Findings
- **Measured: lean pipeline steps** (single process, 10 frames, street).

  | Step | Frame time |
  |---|---|
  | Baseline | 517 ms |
  | Lean post with PCFSoft shadows | 460 ms |
  | + 4-tap PCF | 334 ms |
  | + floor-only receivers | 300 ms |
  | + day look (fog, bloom 0.25, grain, split-tone) | 344 ms |
  | Golden hour | 360–403 ms |
  | Night | 335 ms |

  — [own benchmark c7/c8]
- **Measured: 4 parallel workers × 40 frames, including start-up:**
  - baseline 28.8 s;
  - lean with 4-tap PCF 21.0 s;
  - lean + day look 19.8 s.

  — [own benchmark worker.mjs]
- **Measured: scene render cost by resolution and target.**

  | Target | Time |
  |---|---|
  | Canvas with MSAA | 300 ms |
  | 8-bit render target, no MSAA | 239 ms |
  | 8-bit render target, MSAA ×4 | 293 ms |
  | 720×1280 | 124 ms |
  | 540×960 | 78 ms |

  So MSAA costs about 55–60 ms, and pixel count is the main driver. A fixed part of about 40 ms (shadow pass and per-draw work) does not scale with resolution. — [own benchmark micro]
- **Measured: other costs.**
  - Depth re-render: 43 ms at full res, 15.6 ms at quarter res.
  - `copyFramebufferToTexture` of 1080×1920: about 1.2 ms. This is suspiciously low; treat it as "small".
  - JPEG `toDataURL`: about 20 ms.

  — [own benchmark micro]
- **Source: `FramebufferTexture`.**
  - It is used only with `renderer.copyFramebufferToTexture(texture, position)` and copies the currently bound framebuffer.
  - Its filtering defaults to `NearestFilter`; I set Linear for the bloom downsample.
  - A forum pitfall: pass a filled position vector, or omit it.

  — [three.js docs: FramebufferTexture](https://threejs.org/docs/pages/FramebufferTexture.html); [discourse: Trying to use copyFramebufferToTexture](https://discourse.threejs.org/t/trying-to-use-copyframebuffertotexture/68923)
- **Measured: what the anti-aliasing change looks like.** The current composer output shows jagged outline edges. The lean output, which uses canvas MSAA, is clean (`crop_t20.jpg`). — [own benchmark stills]

### Inferences
- **Lean pipeline recipe.** Implemented and tested in scratch `lean.js`, about 90 lines:
  1. Depth: `scene.overrideMaterial = MeshDepthMaterial({ depthPacking: RGBADepthPacking })` into a 270×480 target, with background and fog nulled and the clear colour white.
  2. Scene: `renderer.setRenderTarget(null); renderer.render(scene, camera); renderer.copyFramebufferToTexture(ft)`.
  3. Bokeh: the existing 13-tap shader, unchanged except that it reads `ft`, with the CoC taken from the quarter-res depth, into a 540×960 target.
  4. Bloom: bright-pass plus 4 blur passes at 270×480.
  5. Final pass to the canvas: `mix(sharp, halfBlur, clamp(|coc| / 0.0025, 0, 1))`, then `+ bloom`, grade, split-tone, vignette and grain.

  Drawn with a `ShaderMaterial` and no colour-space or tone-map includes, the output is written raw, which is correct because the canvas content is already display-referred.

  Known approximation: DoF edges come from quarter-res depth, so in-focus/out-of-focus boundaries can show a slight halo. It was not noticeable in the stills at our small blur radius.
- **Lower internal resolution:**
  - Rendering the scene at 900×1600 and upscaling in the final pass with bilinear filtering is estimated at about 170 ms (interpolating 124 and 239 ms).
  - At 720×1280, about −50 % scene cost (measured).
  - Captions are composited later at full res in Python, so only the 3D gets softer.

  Risk: softness on outlines and sign text. A/B test it at 900×1600 first.
- **Reusing a static background render:** only for shots where the camera is truly locked.
  1. Render the set once to a colour target plus a `DepthTexture`.
  2. Each frame, draw it as a full-screen quad that writes `gl_FragDepth`, then render only the characters.

  Problems: the camera currently drifts every frame (`yaw` includes `0.05*sin(t*0.35)` and the push-in `p`), and character shadows on the set would need a shadow-only receiver pass. The saving could be large on locked shots (the set is about 60–70 % of the pixels; estimate), but applicability is limited until the shot planner adds locked-off shots.
- **"Twos":** rendering on twos only saves time if *both* the camera and the bodies hold for 2 frames. The previous note's "body on twos, mouth on ones" would not reduce render cost. Locked-camera reaction shots could render on twos and duplicate frames in Python, halving render cost for those frames.
- **Keep JPEG transfer** (about 20 ms). Raw `readPixels` is 5 ms, but it pushes 8 MB per frame through CDP, which is likely slower overall (estimate).

### Gaps
- Not measured: the quality of 900×1600 upscaling; the static-background reuse path; whether `copyFramebufferToTexture` timing is accurate under ANGLE/SwiftShader.

---

## 7. Scale for a town: draw calls, InstancedMesh, merging, LOD, billboards

### Takeaway
On SwiftShader, **draw calls are cheap and pixels are expensive**. 2,000 separate meshes cost about the same as 1 InstancedMesh or 1 merged geometry with the same pixels, about 110–135 ms. Triangles cost about 0.2 ms per 1k when small on screen.

So a town is affordable if **screen coverage and overdraw** are controlled:
- fog-faded distance;
- flat backdrop cards or billboards for far buildings;
- frustum culling, which three.js does by default per object.

### Cited Findings
- **Measured: draw-call scaling** (1080×1920, no shadows, MeshStandard, 0.6 m boxes on a grid; the bigger counts cover more screen).

  | Boxes | Separate meshes | InstancedMesh | Merged |
  |---|---|---|---|
  | 100 | 17.4 ms | 17.8 ms | 17.4 ms |
  | 500 | 51.1 ms | 49.0 ms | 60.0 ms |
  | 2,000 | 108 ms | 121 ms | 135 ms |
  | 5,000 | 188 ms | 257 ms | 206 ms |

  — [own benchmark micro2]
- **Measured: triangle throughput.** About 100k triangles of small merged spheres took 23 ms; about 500k took 100 ms. — [own benchmark micro2]
- **Measured: current street set** has 113 draw calls and 1,156 triangles with outlines (`renderer.info`). — [own benchmark c1]
- **Source: available r170 objects.** `BatchedMesh` is in r170 core. `InstancedMesh.setColorAt` provides per-instance colour. `BufferGeometryUtils.mergeGeometries` is in `three/addons/utils`. — [three.js r170 build](https://github.com/mrdoob/three.js/tree/r170/src/objects)

### Inferences
- **Budget, extrapolating from measurements:**
  - a few thousand draw calls;
  - up to about 100–200k triangles;
  - as long as on-screen coverage stays near today's (one layer of set plus characters).

  Overdraw is the enemy. Every visible layer of wall behind wall is shaded, although three sorts opaque objects front-to-back, so early-z limits this.
- **Town layout:**
  - **Near:** a fully modelled street block where the action happens. Instance repeated props (windows, lamps, bins, trees) with `InstancedMesh` and `setColorAt` for variety.
  - **Mid:** simplified boxes with canvas-textured facades: one 256–512 px atlas, windows as emissive texels for night.
  - **Far:** 1–3 large flat cards (canvas-painted skyline) placed in front of a gradient sky, faded by Fog. Cost about equals one full-screen layer, roughly 15–30 ms (estimate based on the fill measurements).
  - Merging geometry is for organisation, not speed, on SwiftShader. Merged did not beat separate meshes in the measurements.
- **Outlines:** keep inverted-hull outlines on characters and near props only (the engine already skips boxes larger than 3). The hulls doubled draw calls and cost about 38 ms on the current set.
- **LOD:** with box geometry, LOD buys little. Prefer culling small far detail (`visible = false` beyond about 20 m) plus fog.

### Gaps
- Not built: a full town stress scene. Its cost is extrapolated from the grid tests.

---

## 8. Prioritised upgrade list and how to verify each

### Takeaway
1. Fix the CI slowdown.
2. Adopt the lean pipeline with 4-tap PCF: measured −27 % wall time, and it adds real anti-aliasing.
3. Spend part of the savings on time-of-day presets, fog, merged grade with grain, and quarter-res bloom.

That set gives the biggest visible "cinematic" jump (verified in stills) for roughly zero net cost compared with today.

### Cited Findings
- All numbers below are from sections 1–7: [own benchmarks]; [three.js r170 shadow chunk](https://github.com/mrdoob/three.js/blob/r170/src/renderers/shaders/ShaderChunk/shadowmap_pars_fragment.glsl.js); [three.js r170 EffectComposer](https://github.com/mrdoob/three.js/blob/r170/examples/jsm/postprocessing/EffectComposer.js); GitHub Actions run 47570277475.

### Inferences
Each item gives its effect on frame time (single-process, measured unless marked as an estimate) and how to verify it.

| # | Upgrade | Frame time effect | Verify by |
|---|---|---|---|
| 0 | Diagnose the 7–8× slower GitHub render: log the WebGL renderer string and per-frame ms; try Playwright Chromium; try 2 vs 4 workers | potentially several× (estimate) | the same 40-frame benchmark on the runner |
| 1 | 4-tap PCF chunk patch, PCFShadowMap, `radius` 1.5, fewer receivers | −120 to −160 ms | A/B stills at fixed t; check shadow edges and acne (tune `normalBias`) |
| 2 | Lean post pipeline (canvas MSAA, framebuffer copy, quarter-res depth, half-res bokeh, one final pass) | −57 ms alone, −183 ms with #1 | 1:1 crops (AA), DoF look at fixed t, 4-worker throughput |
| 3 | Merge grade + split-tone + vignette + grain (+ subtle CA) into the final pass | ±0 | stills; grain must be re-seeded per frame (`seed` uniform) |
| 4 | Time-of-day presets per episode (day / golden / night) with fog | 0 to +15 ms | stills per preset; check that faces stay readable (night needs a camera key, +11 ms) |
| 5 | Quarter-res bloom on emissives (windows, signs, lamps, ATM) | +10–30 ms | stills at night and golden hour; watch white walls blooming in day (threshold 0.85–0.9) |
| 6 | Baked vertex-colour AO on set boxes, plus blob contact shadows under characters and props | about 0 ms (estimate) | stills; corners and feet should read grounded |
| 7 | Small canvas textures (256–512 px atlas) on facades, floors and roads; per-instance colour variation | +20–30 ms per full-screen textured layer | stills at 1:1; avoid 2048 px |
| 8 | Rain option: `LineSegments` streaks plus darker, glossier floor plus a cool grade | about 0 to +16 ms | stills / short clip |
| 9 | Height fog via `onBeforeCompile` | +0–5 ms (estimate) | stills |
| 10 | Internal resolution 900×1600 with upscale in the final pass | about −70 ms (estimate) | 1:1 crops of outlines and signs vs full res; keep only if indistinguishable on a phone |
| 11 | Bevels only on characters and hero props | +5–15 ms (estimate; set-wide was +54) | stills |
| — | Avoid: SSAO/GTAO, full-res UnrealBloom (+100 ms), a separate LUTPass (+38 ms), 2048 textures, PCFSoft | — | — |

**Verification method (general):**
- **Harness.** Reuse the scratch harness pattern: a copy of `world.js` with a render hook. It reports per-frame ms over 10 frames spread across an episode, a 4-worker × 40-frame wall time, and stills at fixed times (t = 20 and 45 s) for each config.
- **Contact sheet.** Compare the stills side by side, using full-frame thumbnails and 1:1 crops.
- **Objective checks:**
  - a luminance histogram (contrast and clipped highlights);
  - mean saturation;
  - SSIM against the baseline, to catch accidental geometry or camera changes when only the look should differ.
- **CI regression guard.** Keep "ms per frame" in the CI log so changes show up immediately.

### Gaps
- No user-perception testing of which preset reads as "more cinematic"; that judgement comes from the stills.
- Costs on the GitHub runner may scale differently from this container: SwiftShader threads compete with 4 workers, and the CPU model differs.
