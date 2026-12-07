# Error-proof process for the Bix & Brutus pipeline: catching script, timeline, render and audio errors before publishing, and staging big changes safely

Scope and evidence conventions. This note does NOT repeat the 11 engine-state checks (`qa_overlap`, `qa_locomotion`, `qa_contact`, `qa_pose`, `qa_face`, `qa_frame`, `qa_cuts`, `qa_motion_cam`, `qa_signs`, `qa_scale`, `qa_camera_geo`), the contact sheet or the torture corpus already proposed in `reports/Cidade Bix e Brutus e visual 3D.md` and `research_notes/Cidade Bix e Brutus e visual 3D/animation_qa_camera.md`. It covers the process around them and the gaps they leave.
- **[repo]** = my own reading of the repository and of the GitHub Actions API on 2026-12-07: `.github/workflows/render.yml`, `shorts/render3d.py`, `shorts/render.py`, `engine3d/render.mjs`, `engine3d/stills_debug.mjs`, the episode JSONs, and run/job logs fetched with `gh api`.
- **[source]** = an outside fact with a link. Network caveat: WebFetch could not reach chromium.googlesource.com, developer.chrome.com or the mirror of a GitHub GPU-testing blog post (host not allowed in this session). Facts from those pages come from search-result summaries and are flagged as such. Allowing those hosts in the session's network settings would let them be checked in full.
- **[inference]** = my own recommendation or arithmetic.

## Facts from the repository that drive everything below [repo]

1. **The repository is private** (`gh api repos/frlife422-tech/auto-shorts` returns `"private": true`). On GitHub's standard runners, `ubuntu-latest` gives a **private** repo **2 vCPU / 8 GB**, against 4 vCPU / 16 GB for a public repo ([GitHub Docs: hosted runners](https://docs.github.com/en/actions/reference/runners/github-hosted-runners); [GitHub blog, Jan 2024](https://github.blog/news-insights/product-news/github-hosted-runners-double-the-power-for-open-source/)) [source, from search summary]. The earlier benchmark container had 4 vCPU. So `RENDER_WORKERS = min(4, cpu_count)` resolves to **2 workers on CI**.
2. **CI timing in the latest run** (run 47708113172, 2026-12-06, image `ubuntu-26.04` version 20261129.15.1, `CHROME_PATH=/usr/bin/google-chrome`). EN printed `frame 0/2066` at 22:38:46 and `frame 900/2066` at 23:50:40, then `frame 1050` at 23:59:55. After that, frames 1200–1950 came out about 12 s apart per 150 frames. This is the classic two-chunk pattern. Worker 1 rendered frames 0–1032 in about 81 min, which is **about 4.7 s per frame per Chromium process**. Worker 2 finished its half in parallel and then only had to be encoded. The aggregate is about 2.35 s per frame. The benchmark container measured about 0.47–0.54 s per frame in a single process. The Render step took 83 min for EN and 83 min for PT, and the job took about 84 min per language.
3. **Minutes budget is at risk.** The 9 workflow runs from 2026-12-01 to 2026-12-07 sum to about **757 wall-minutes**. One daily run of both languages is about 168 min, which is about **5,000 min per month**. GitHub includes **2,000 min per month on Free** and **3,000 on Pro/Team** for private repos. Standard runners are **free and unlimited for public repos** ([GitHub Docs: Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)) [source, search summary]. I could not read the account's plan or spending limit, because the billing API is outside this session's repository scope. If the account is on Free with no payment method, the daily render will stop partway through the month. **This needs checking first.**
4. **The workflow publishes without any gate.** Steps are Pick episode → Install → Render → `gh release delete "$TAG" --cleanup-tag` → `gh release create` → Mark rendered. There is no QA step and no preview. Re-rendering **deletes the previous release** with the same tag, so a bad re-render destroys the last good video. No artifacts are kept: timeline, plan, stills and logs are lost when the runner ends.
5. **The browser is unpinned.** CI uses the runner's Google Chrome stable, which changes whenever GitHub updates the image (image version 20261129 in the latest run). Locally the scripts fall back to Playwright's `chromium-1243`. Pixels and speed can therefore change with no commit in the repo.
6. **The engine is deterministic given fixed inputs.** There is no `Math.random`, `Date.now` or `performance.now` in `world.js`/`scene.html`. Positions, poses and camera are a pure function of t (per the earlier report). The non-deterministic inputs are TTS audio (ElevenLabs), which sets line timing, and the browser and GL backend version.
7. **Caption placement gaps that the 11 checks do not cover.** In `shorts/render.py` `overlay()`, word captions are centred at **y = 820 px** (about 43% of 1920). That is inside the face band the earlier report recommends for heads (35–50%). They are allowed to be up to **W − 40 = 1040 px wide**, which runs into the right-hand ~96 px button column of Shorts and Reels. The hook banner sits at y = 170 px. None of the 11 checks tests **caption versus face** overlap, or caption width against the safe area.
8. **Script statistics** for the last 4 episodes: lines run up to 15 words / 76 characters (0012 PT). EN 0012 has 189 words over about 68.9 s, which is about **2.7 words/s**. The PT Bix voice is sped up with `atempo 1.15` (`shorts/tts_eleven.py`).

---

## 1. How studios and teams automate visual QA: golden images, perceptual diffs, determinism, torture scenes, bug-to-test discipline

### Takeaway
The mature pattern, seen in Chromium GPU tests, Unreal's screenshot tests and Sea of Thieves, has four parts. First, freeze everything that can vary (browser/GPU stack, inputs, noisy features). Second, compare renders of fixed test scenes against approved "golden" images, with tolerance tuned per test. Third, put a human triage step in front of every new baseline. Fourth, run a fast core set on every change and the full set on a schedule. Perceptual metrics (FLIP, SSIM) beat raw pixel counts for rendered images, but any fuzzy diff can let real regressions pass, so it is a backstop to deterministic engine-state checks, not a replacement.

### Cited Findings
- Chromium's GPU pixel tests use Skia **Gold**. Image comparison runs in an external service rather than on the test machine, and Gold can hold **several approved images per test**, which suits tests that legitimately produce two or three valid outputs. The default is exact matching. For noisy tests the doc suggests **inexact matching**, configured per test via a `matching_algorithm` field in `PixelTestPage`. A helper script, `determine_gold_inexact_parameters.py`, searches for parameters (fuzzy diff plus an optional Sobel edge filter, tuned by `binary_search` or `local_minima`). The doc warns that fuzzy diffing "introduces its own set of issues such as possibly causing a test to erroneously pass", and names `Pixel_CSS3DBlueBox` as a known noisy test needing extra triage — [Chromium docs: GPU Pixel Testing With Gold](https://chromium.googlesource.com/chromium/src/+/4f9093bc7d70b3a2ff94de0a16ef5b680edb8a3e/docs/gpu/gpu_pixel_testing_with_gold.md) (search summary of several doc revisions; page not fetchable here).
- Unreal Engine's automation has a **Functional Screenshot Test Actor** placed in a test level, or a screenshot taken inside an existing Functional Test, plus a Screenshot Comparison browser in Session Frontend. A **Tolerance** setting (per colour channel and brightness) and a separate **MaximumLocalError** (applied after colour tolerance) control acceptance. The docs recommend **disabling noisy rendering features** when capturing for comparison — [Epic: Screenshot Comparison Tool](https://dev.epicgames.com/documentation/en-us/unreal-engine/screenshot-comparison-tool-in-unreal-engine); [FAutomationScreenshotOptions API](https://dev.epicgames.com/documentation/unreal-engine/API/Developer/FunctionalTesting/FAutomationScreenshotOptions) (search summaries).
- Playwright's `toHaveScreenshot` (built on pixelmatch) exposes `threshold`, a per-pixel colour tolerance from 0 to 1 that Playwright defaults to 0.2. Pixelmatch's own default is 0.1. It also exposes `maxDiffPixels` (absolute count) and `maxDiffPixelRatio` (fraction). Practitioner guides advise using a small `maxDiffPixelRatio` for animation and gradients rather than raising `threshold` — [Playwright SnapshotAssertions](https://playwright.dev/docs/api/class-snapshotassertions); [camoa dev-guides: pixelmatch inside Playwright](https://camoa.github.io/dev-guides/testing/visual-regression/pixelmatch/pixelmatch-inside-playwright/) (third-party; search summaries).
- NVIDIA **FLIP** (HPG 2020) is a full-reference difference evaluator built for **rendered images against a reference**. It models an observer flipping between the two images and accounts for viewing distance and pixel size. It outputs a per-pixel error map, and the authors now recommend **mean FLIP** as the single-number summary. The standard version is LDR only. Code ships in C++, CUDA, NumPy/SciPy and PyTorch, and as the pip package `flip-evaluator` — [NVIDIA Research: FLIP](https://research.nvidia.com/publication/flip); [FLIP paper PDF](https://research.nvidia.com/sites/default/files/node/3260/FLIP_Paper.pdf); [PyPI flip-evaluator](https://pypi.org/project/flip-evaluator/1.5/).
- **Sea of Thieves** (Rare, GDC 2019, Robert Masella): the team built a framework so anyone on the team could write automated tests. Test types were unit, integration, behaviour-tree and multiplayer integration. A third-party copy of the slides reports about **10,000 tests, roughly 90% unit tests**, run remotely through TeamCity, with **a core set run before every check-in** — [GDC Vault: Automated Testing of Gameplay Features in Sea of Thieves](https://gdcvault.com/play/1026366/Automated-Testing-of-Gameplay-Features); [GDC news](https://gdconf.com/news/sea-thieves-devs-share-automated-testing-tips-gdc-2019) (counts from an unverified third-party slide copy). The method was later adapted to Minecraft — [GDC Vault 2021](https://gdcvault.com/play/1027345/Lessons-Learned-in-Adapting-the).
- **Netflix** (tech blog, Aug 2025) automated **pixel-error detection** (hot/dead pixels) in its QC. The model works at full resolution, because downsampling would hide small errors, and uses temporal information to tell artifacts from specular highlights. It was trained on a **synthetic error generator** overlaid on catalogue frames. Netflix reports near-perfect recall, and a proof of concept cut full-frame manual QC from hours to minutes — [syndicated copy of the Netflix Tech Blog post](https://noise.getoto.net/2025/08/12/accelerating-video-quality-control-at-netflix-with-pixel-error-detection/); [TVBEurope summary](https://www.tvbeurope.com/media-delivery/how-netflix-automates-pixel-error-detection-to-enhance-qc-process-and-drive-creativity). Netflix also runs a separate QC process for delivered content — [Netflix Backlot: Introduction to QC](https://backlothelp.netflix.com/hc/en-us/articles/115000353211-Introduction-to-Netflix-Quality-Control-QC).
- A 2026 study on clipping detection found VLMs produce many false positives near contact and work best as candidate filters, which supports deterministic checks as the deciding layer — [arXiv 2607.25921](https://arxiv.org/abs/2607.25921v1) (already cited in the earlier report; repeated only as context).

### Inferences
- **Two layers of tests, with different jobs [inference].**
  - (a) **Engine-state assertions** (the 11 checks) decide whether a frame is correct. They catch new bugs in new episodes.
  - (b) **Golden-image regression** decides whether a change altered anything it should not have. It is the tool for staging the lean pipeline, the lighting look, the city set and a browser swap. It is not a bug detector for new episodes, because a new episode has no golden.
- **Golden set design for this project [inference].**
  - The torture timelines, plus 3–5 fixed timestamps from each already-published episode (for example t = 5, 20, 45 s and the frame of each contact). That is about 40–60 stills.
  - Rendered at **540×960** (and 270×480 for a quicker tier), PNG, stored in the repo under `qa/golden/<engine-version>/`. At ~100–250 KB each, that is under ~15 MB.
  - Freeze the timelines (`build/<id>/timeline_<lang>.json`) alongside them, so TTS timing cannot change the input. This applies Unreal's "disable noisy features" idea: the only noisy inputs here are TTS timing and the browser.
- **Metric choice [inference].**
  - With the browser pinned, the same commit should give bit-identical or near-identical frames, so default to **exact or near-exact** (pixelmatch `threshold` 0.1, `maxDiffPixelRatio` ≤ 0.001).
  - For intended pixel changes (browser swap, AA change), use **mean FLIP** plus an SSIM floor (for example SSIM ≥ 0.95 at 540×960, as the earlier report proposed for the lean pipeline). Then **look at the FLIP error map**, not only the number.
  - Follow Gold's model: **several approved images per test** are allowed. A diff above tolerance is **"untriaged"** and blocks until the owner or developer approves it.
- **Synthetic-defect self-test (from Netflix's synthetic error generator) [inference].** For every check, keep a "mutant" input that must fail: an arm box rotated through the other body, a run with zero root speed, a camera yaw forced to 90°, a caption forced over the face. Run them in CI. If a mutant ever **passes**, the check has silently broken. This complements the earlier rule that each check must first fail on the known bug.
- **Core set vs full set (Sea of Thieves) [inference].** On every push that touches `engine3d/` or `shorts/`, run lint + engine-state QA on the torture corpus + golden stills at 270×480 (minutes). Nightly or before an engine flag flip, run golden stills at 540×960 for all published episodes.

### Gaps
- I found no public description of Pixar, DreamWorks or Netflix Animation pipelines running golden-image CI on shots. Studio pipeline practice beyond Netflix's QC posts is undocumented in what I could reach.
- The Chromium Gold doc and the Unreal pages were only seen as search summaries. Exact default parameter values (max differing pixels, delta threshold, Sobel cutoff) were not available.
- No published threshold for "acceptable" FLIP or SSIM on stylised CG video was found. The numbers above are engineering starting points to calibrate.

## 2. Cheap preview render + automated checks + contact sheet before the full render: time saved

### Takeaway
Render cost scales with pixels × frames. A 270×480, 10 fps preview with shadows and post-processing off should cost roughly **1/20–1/40 of the full render**: about **2–5 min instead of ~83 min per language** on today's CI. On the lean pipeline with a fixed runner, a few seconds to about a minute. Combined with the pure-JS engine-state checks (seconds), this moves almost all failures to before the expensive step.

### Cited Findings
- [repo] Full render on CI: Render step 83 min per language (EN 2066 frames, PT 2079 frames, 30 fps, 1080×1920); about 4.7 s per frame per process with 2 processes.
- Measured earlier in the benchmark container (earlier report, [MEDIDO]): scene-only render of about 280–300 ms at 1080×1920 with PCFSoft shadows, 146 ms without shadows, 78 ms at 540×960, of which about 40 ms is fixed cost. A full-screen pass costs ≥ ~15 ms at full resolution and ~1.5 ms at quarter resolution. The full pipeline costs 470–540 ms per frame.
- [repo] `make_video.py` already supports `--preview N` and `--start`, and `engine3d/stills_debug.mjs` renders stills at given times and prints the movement plan. The building blocks exist, but nothing in CI uses them.

### Inferences
- **Arithmetic [inference].** Preview = 10 fps instead of 30 (×1/3 frames). 270×480 is 1/16 of the pixels, but the ~40 ms fixed cost dominates, so per-frame cost is perhaps ~50–60 ms against ~500 ms (×~1/9). Shadows, bokeh and bloom are off. Total ≈ 1/27 of the full render. On CI's current 2 vCPU at 4.7 s per frame-process, the preview is about 690 frames × ~0.5 s ≈ 3–6 min. After the runner fix and the lean pipeline it would be under 1 min. These are estimates. Measure in stage 0.
- **What the preview produces.** A preview MP4 with captions and audio, so the owner can check gag timing and caption placement on the phone. A contact sheet with one still per shot plus every flagged frame. A `qa.json` with each check's worst value and timestamp. A caption-overlay sheet: the caption frame of every chunk at full resolution, cropped, because caption problems are invisible at 270×480.
- **Where the time goes on a failure.** Today an error costs 83 min of runner time per language plus a day of calendar time, because the owner only sees it after publishing. With lint (seconds) → engine-state QA (≤ 1 min) → preview + contact sheet (≤ 5 min), a failing episode is stopped in under 10 min. The full render then runs only on episodes that are green or explicitly approved.
- **The preview cannot catch everything.** Thin aliasing, shadow acne in hair (seen in `crop_t20.jpg` earlier), sign legibility and fine clipping need full resolution. So the full render also gets a post-render check (see question 4), with full-resolution crops at flagged times.

### Gaps
- Preview cost at 270×480 / 10 fps was not measured on the runner or in the container. The 1/20–1/40 factor is extrapolated from the earlier per-pass measurements.

## 3. Pre-render linting of scripts and timelines (schema, text, acts/marks, shot variety, captions, 9:16 safe areas)

### Takeaway
A Python linter that runs before TTS (seconds, no API cost) should enforce a JSON Schema for episodes and text rules per language. A second pass after TTS (timeline lint) checks timing against the real audio. Caption width and caption-versus-face rules matter here, because the current caption position (y = 820, up to 1040 px wide) overlaps faces and the right-hand UI column, which the 11 checks do not test. Platform safe zones have **no official pixel figures**. Use the conservative vendor consensus (central ~900×1400, bottom ~300 px and right ~96–120 px reserved) and test the actual upload once per platform.

### Cited Findings
- Netflix timed-text rules: **42 characters per line** for most Latin-alphabet languages, **max 2 lines**, minimum event duration **5/6 s**. Reading speed is set per language. Examples: Dutch adult content up to **17 chars/s** (children's 13), Hindi 22 (children's 18) — [Netflix subtitle template guide](https://backlothelp.netflix.com/hc/en-us/articles/219375728); [Netflix general requirements](https://backlothelp.netflix.com/hc/en-us/articles/215758617); [Netflix Dutch guide](https://backlothelp.netflix.com/hc/en-us/articles/215350158-Dutch-Timed-Text-Style-Guide); [Netflix Portuguese guide](https://backlothelp.netflix.com/hc/en-us/articles/216787938-Portuguese-Timed-Text-Style-Guide) (search summaries; I did not get the English or Portuguese chars/s figure).
- Safe zones for 1080×1920 (third-party, conflicting):
  - YouTube Shorts blocks roughly the bottom 300 px (channel/subscribe), the right 96 px (buttons) and the top 120 px, which leaves a central safe area of about 984×1500 — [Kapwing Shorts safe zone](https://www.kapwing.com/video-editor/youtube-shorts/safe-zone).
  - TikTok central safe zone about 900×1492, Reels about 996×1400, and a cross-platform "universal" zone of **900×1400 centred** — [adaptlypost 2026 guide](https://adaptlypost.com/en/blog/social-media-safe-zones-2026-complete-guide); [reap.video](https://reap.video/blog/short-form-video-safe-zones); [Tella](https://www.tella.com/docs/help/editing/social-safe-zones).
  - Meta's guidance for Reels ads is to keep key messages in the safe zone, and it offers a checker. No official YouTube or TikTok pixel spec was found ([search summary](https://www.jonloomer.com/tiktok-instagram-reels-safe-zones-templates/amp/)).
- [repo] Captions are centred at y = 820 with max width 1040 px. The hook banner is at y = 170 (top edge) and the CTA at y = 820. Caption chunks hold ≤ 3 words or break on a 0.35 s gap. Acts used across episodes include `run`, `pat`, `highfive`, `pushup`, `lift`, `sit_eat`, `plank`, `curl`, `squat` and `flop`. `mark` (e.g. `"floor"`), `run_len`, `sfx`, `react` and `emo` also appear per line. `set` is optional and is null in 0001–0008.

### Inferences
**Lint pass A: script lint, before TTS (`tools/lint_episode.py`, < 1 s, blocking) [inference]:**
1. **JSON Schema** (`episodes/schema.json`, checked with the `jsonschema` package):
   - Required fields: `id`, `hook.{en,pt}`, `title.{en,pt}`, `lines[].{who,en,pt}`.
   - Enums: `who ∈ {bix, brutus}`; `act` ∈ the engine's list of known acts, exported from `world.js` into `qa/acts.json` so the engine and the linter can never drift; `emo` and `react` ∈ known emotes; `set` ∈ known sets; `mark` ∈ the marks the chosen set defines.
   - Required companions: `run_len` only with `act: run`; `not_before` must be a valid date.
   - Unknown keys are an **error**, which catches typos like `"acts"`.
2. **Bilingual parity:** every line has both languages. The PT/EN character ratio per line falls in [0.7, 1.5]. The same `!`/`?` sentence type in both. Hashtag count and title length are within platform limits.
3. **Text rules per line:** ≤ ~14 words (0012 has a 15-word line). No digits that TTS reads badly in the other language. A pronunciation dictionary check for names (Bix, Brutus) and slang.
4. **Act/mark validity in context:** contact acts (`pat`, `highfive`, shove) need the other character on the same set, not seated or on a machine. `run` needs a set with a route of at least `run_len` metres. No two consecutive lines with the same large-motion act by the same character.
5. **Shot-variety and pacing rules (warn, not block):** no more than 3 consecutive lines by one speaker. At least one physical act every ~10 s. Hook ≤ 7 words, and the hook banner fits in ≤ 2 lines at its font size (measure with Pillow, the same code as `render_banner`).

**Lint pass B: timeline lint, after TTS, before any rendering (blocking unless marked):**
6. **Speech rate:** words/s per line within [1.8, 3.6]. Today's average is ~2.7. Flag lines where the `atempo` speed-up pushes PT above that. Each caption chunk is on screen ≥ 0.3 s, and every line ≥ 5/6 s (Netflix minimum event duration as a sanity floor).
7. **Caption geometry, measured with the real font:**
   - Every chunk rendered by `render_caption` at pop scale 1.18 must be ≤ **888 px wide**, i.e. inside x ∈ [96, 984]. Today the code allows 1040 px and silently shrinks the font. Fail instead, and let the linter suggest a shorter chunk.
   - The hook banner must fit inside x ∈ [96, 984] and y ≥ 120.
   - **New check not in the 11:** each caption's screen box must not overlap any **face box** projected by the engine for that frame (export per-frame head boxes from the engine-state QA pass). If it does, move the caption band to y ≈ 1250–1450 for that shot, or reframe. Test the CTA the same way.
8. **Audio-timeline sanity:** no line overlaps the next (`start_{i+1} ≥ end_i`). Total length ≤ the target (e.g. ≤ 60–75 s). The mouth track is non-zero during each line. The `beats` list matches the "huss" count of push-up lines. Every `sfx` time falls inside the episode.
9. **Plan lint, using `render.mjs plan`, which already exists:** every contact in `planSummary()` has a time inside its line. No move ends outside the set bounds. The count of planned contacts equals the count of contact acts in the script. A missing contact means the planner silently dropped it.

**Safe-area constants [inference]:** use one config shared by engine QA, captions and cover: `SAFE = {x: [96, 984], y: [120, 1620]}` for faces and text on 1080×1920. That is the stricter union of the Kapwing YouTube figures and the ~900×1400 cross-platform zone. A **once-per-platform manual check** is the only real ground truth: upload one private test video with markers at the zone edges, screenshot it on the phone, and record the screenshot in `qa/safe_zones/`.

### Gaps
- No official YouTube, TikTok or Instagram pixel specification for 2026 UI overlays was found. All figures are vendor estimates and they disagree (900×1400 vs 984×1500).
- No sourced words-per-second norm for comedic short-form dialogue was found. The [1.8, 3.6] band is an inference anchored on the episodes' current ~2.7 words/s and Netflix's reading-speed logic.
- English and Brazilian Portuguese Netflix reading-speed figures were not in the search results.

## 4. Gating releases in CI: fail vs warn, human review on the phone, canary, feature flags, fallback engine, re-render policy

### Takeaway
Split the workflow into gated stages: lint → QA → preview → full render → post-render checks → **draft** release → owner publishes. Each check is either blocking or "warn and show on the contact sheet". New checks start in **shadow mode** (warn) over all published episodes before they become blocking. GitHub's built-in "required reviewers" approval is **not available for private repos on Free/Pro/Team**, so the owner's phone approval should use **draft releases**: the owner makes the release public, or simply posts it. A failed episode must never delete the previous good release. Engine changes ship behind an explicit `engine`/`look`/`set` version field that is pinned per episode, with the old path kept as a fallback.

### Cited Findings
- GitHub environment protection rules: on **GitHub Free, Pro and Team, required reviewers and wait timers are only available for public repositories**. A community report says a Team-plan organisation could not see required reviewers on a private repo, and that it needs Enterprise — [GitHub Docs: deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments); [GitHub community discussion](https://github.com/orgs/community/discussions/202852) (search summaries).
- Chromium Gold: new images that do not match an approved baseline need **triage** (approve or reject), and inexact matching can wrongly pass — [Chromium Gold doc](https://chromium.googlesource.com/chromium/src/+/4f9093bc7d70b3a2ff94de0a16ef5b680edb8a3e/docs/gpu/gpu_pixel_testing_with_gold.md) (search summary).
- Sea of Thieves ran a core test set before every check-in, with the full suite run remotely — [GDC Vault](https://gdcvault.com/play/1026366/Automated-Testing-of-Gameplay-Features) (third-party slide numbers).
- [repo] Today the workflow runs `gh release delete "$TAG" --yes --cleanup-tag`, then `gh release create`, with no draft flag. `state/rendered.txt` is appended after publishing. `concurrency: render`, `max-parallel: 1`, `timeout-minutes: 150`.
- Audio QA references:
  - Loudness: third-party guides put YouTube playback normalisation at about **−14 LUFS integrated** with a **−1 dBTP** true-peak ceiling. One guide says −16. No official YouTube document was found. FFmpeg's `loudnorm` (EBU R128) supports a two-pass measure-then-apply mode — [dev.to loudnorm guide](https://dev.to/javidjamae/ffmpeg-loudnorm-filter-ebu-r128-loudness-normalization-guide-15d4); [ffmpeg-normalize](https://pypi.python.org/pypi/ffmpeg-normalize).
  - ASR round-trip: transcribing TTS output with Whisper (or NeMo) and scoring WER/CER against the script is used as an automated gate, with flagged items going to human review — [NVIDIA Riva: Evaluate a TTS pipeline](https://docs.nvidia.com/deeplearning/riva/user-guide/docs/tutorials/tts-evaluate.html).
  - Limits: ASR can "correct" bad pronunciation, giving 0% WER on audibly wrong speech, and is weakest on rare names. Deepgram suggests phoneme error rate plus a pronunciation reference list — [Deepgram: PER for TTS accuracy](https://deepgram.com/blog/per-new-standard-measuring-tts-accuracy); [arXiv 2610.31470](https://arxiv.org/pdf/2610.31470).

### Inferences
**Pipeline shape, as jobs in `render.yml` [inference]:**
1. `lint`: lint pass A, then TTS (cached), then lint pass B. Fails fast, costs ~1–3 min.
2. `qa`: the 11 engine-state checks plus caption-versus-face. Output: `qa.json` plus a contact sheet. Blocking checks fail the job. Warning checks are listed.
3. `preview`: 270×480 / 10 fps render, plus caption crops at full resolution. Uploaded with `actions/upload-artifact` (and attached to the draft release; see 6).
4. `render`: full render, only if 1–3 are green, or if a human set `force: true` on `workflow_dispatch` with a reason that gets logged.
5. `postcheck`, on the real MP4, cheap and deterministic, all with ffmpeg/ffprobe:
   - Duration within 1 frame of the timeline; resolution 1080×1920; 30 fps; yuv420p; audio present.
   - **Black/frozen-frame detection** (`blackdetect`, `freezedetect`).
   - **Loudness** via `ebur128`: integrated within −16 to −13 LUFS, true peak ≤ −1 dBTP. Otherwise apply two-pass `loudnorm` and re-mux.
   - **Silence gaps** > 0.8 s inside the dialogue (`silencedetect`), since the owner asked for continuous dialogue.
   - **Clipping** (sample peaks at 0 dBFS).
   - **Golden diff of the same frames as the preview's contact sheet** at 540×960, to prove the full render matches what was checked. A mismatch means a nondeterminism bug.
   - **ASR round-trip** with `faster-whisper` small/medium on CPU: WER per line ≤ ~15%, line order correct, **right language in each track** (catches a PT voice in the EN video). Any failing line → warn and show on the contact sheet. Persistent failures on names → add them to the pronunciation list.
6. `publish`:
   - **`gh release create --draft`** (or `--prerelease`) with the video, cover, caption, contact sheet and `qa.json` summary in the notes (e.g. "QA: 0 fail, 2 warn — see sheet").
   - The owner opens the draft on the phone (GitHub mobile shows drafts to the owner). Posting is the approval. Optionally, publishing the draft triggers a `release: published` workflow that appends to `state/rendered.txt` and `state/published.csv`.
   - The free alternative to required reviewers is an `/approve` comment on an auto-created issue, which a small `issue_comment` workflow reads. This is more machinery than drafts. Prefer drafts.
7. **Never delete a published release.** Tag re-renders `ep-0012-en-r2`. Keep r1 until the owner deletes it. `state/rendered.txt` should record `id_lang engine_version tag`.

**Fail vs warn policy [inference]:**
- **Block:** schema errors; unknown act or mark; caption overflow; caption over a face; any face check failing on a close-up; interpenetration above threshold outside contact windows; running in place; a contact that misses its target; camera inside geometry; black or frozen frames; loudness outside range; missing audio; wrong language detected.
- **Warn:** pacing and variety rules; near misses within 20% of a threshold; ASR WER on a single word; minor golden diffs on stills when the engine did not change.
- **New checks are always born as "warn" (shadow mode).** Run them on all 12 published episodes. Look at every flagged frame. Calibrate the threshold. Promote to "block" only when false positives on the corpus are ~0 and the known bug is still caught. This is the triage loop from Gold applied to thresholds.
- A **waiver file** (`qa/waivers.yml`: episode, check, time window, reason, who, date) is the only way to ship a red check. Every waiver is shown in the release notes. This keeps "just ship it" visible.

**Canary, flags and fallback [inference]:**
- Each episode JSON carries (or inherits from `config/defaults.json`) `engine: "v2"`, `pipeline: "classic" | "lean"`, `look: "classic" | "golden" | ...` and `set: ...`. The workflow passes them through to `render3d.py` and `world.js`.
- **Changing a default is a one-line PR**, and so is the rollback. Per-episode pins let a canary episode use the new path while the daily queue stays on the old one.
- Keep the old engine runnable. Either keep both code paths behind the flag (preferred for small changes like the shadow patch), or, for larger rewrites, tag the last good engine (`engine-v2`) and let the workflow check out `engine3d/` at the pinned tag via a second `actions/checkout` with `ref:` and `path:`. Delete the fallback only after ~2 weeks of clean published episodes on the new path.
- **Canary = re-render an already-published episode (not published again) plus one new episode with the new flag.** Both must be green on QA. The re-render must pass a golden comparison against its published frames (FLIP map reviewed). The owner watches both previews on the phone before the default flips.

**Re-render policy [inference]:**
- Re-render a published episode only when (a) a blocking defect is found in it after release, and (b) the fix is in and the episode passes the gate on the current engine.
- The episode is pinned to the engine version it was rendered with unless re-rendered on purpose. Upgrading the engine does not silently change old episodes.
- Freeze TTS per episode, cached by a hash of text + voice id + settings, so a re-render has the same timing and only the intended change shows in the golden diff.

### Gaps
- I could not confirm how GitHub mobile handles **draft** releases for a private repo's owner, i.e. whether the video plays and downloads from a draft on the phone. This needs a one-time manual test.
- No official YouTube loudness target was found. −14 LUFS comes from consistent but third-party sources.
- I could not read the account's GitHub plan, so I cannot say whether environments or required reviewers are available at all. The docs say not for private repos below Enterprise.

## 5. Diagnosing slow headless WebGL on GitHub Actions runners

### Takeaway
The biggest documented, verifiable cause applies here: **a private repo's `ubuntu-latest` has 2 vCPU, not 4**, and the job runs 2 Chromium/SwiftShader processes plus Python overlay and x264 `medium` encoding on those 2 cores. Measured CI cost is ~4.7 s per frame per process against ~0.5 s in a 4-vCPU container. CPU starvation and oversubscription plausibly explain a large part of that; it has not been tested. Standard runners have no GPU, only Chromium's built-in SwiftShader. GPU runners are paid larger runners and are not free even for public repos. The browser on CI is the runner image's Google Chrome stable, unpinned. A structured experiment of about 1 hour of runner time can settle the cause.

### Cited Findings
- [repo] Private repo; CI log shows `Image: ubuntu-26.04`, `CHROME_PATH: /usr/bin/google-chrome`. Frames 0→1050 of 2066 took 22:38:46 → 23:59:55 (≈81 min). The remaining frames were emitted at ~0.08 s each, so 2 workers were in use, matching `min(4, cpu_count) = 2`.
- Runner sizes: `ubuntu-latest` is 4 vCPU / 16 GB for public repos and 2 vCPU / 8 GB for private repos — [GitHub Docs: hosted runners](https://docs.github.com/en/actions/reference/runners/github-hosted-runners); [GitHub blog Jan 2024](https://github.blog/news-insights/product-news/github-hosted-runners-double-the-power-for-open-source/). Larger runners are billed even in public repos, and included minutes do not apply to them — [GitHub Docs: Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions) (search summaries).
- Headless Chrome disables the GPU by default. A standard Ubuntu runner has no GPU drivers beyond Chromium's built-in SwiftShader. GitHub's GPU runner image ships Mesa/llvmpipe. One write-up reports that moving tests back to a standard runner meant SwiftShader and 5+ min test times. A GPU runner still needs xvfb or headed mode, flags and drivers — [Chrome for Developers: Supercharge Web AI testing](https://developer.chrome.com/blog/supercharge-web-ai-testing); [Dave Snider: GPU tests](https://davesnider.com/posts/gputests) (search summaries; pages not fetchable here).
- Since Chrome 130 the automatic WebGL fallback to SwiftShader is deprecated and needs `--enable-unsafe-swiftshader`. `--use-gl=angle --use-angle=swiftshader` selects SwANGLE. Chromium developers warned against passing legacy flags such as `--use-gl=swiftshader-webgl`, which "will break Chrome's graphics stack" — [Chromium SwiftShader doc](https://chromium.googlesource.com/chromium/src/+/da170c2267b2201954efe1c8fa5d2d89ab09f7bf/docs/gpu/swiftshader.md); [Launchpad bug 1959416](https://bugs.launchpad.net/bugs/1959416); [chromium-dev: headless_shell, webgl](https://groups.google.com/a/chromium.org/g/chromium-dev/c/lmVbfQKFEUA) (search summaries).
- SwiftShader runs shaders on multiple threads and SIMD lanes but does not compile shaders in parallel (maintainer, 2021). One user reported multi-threading did not reduce rendering time much (2021, older GLES build, now replaced by SwANGLE) — [SwiftShader Google Group](https://groups.google.com/g/swiftshader/c/rogUtf-SXNY); [SwiftShader docs](https://swiftshader.googlesource.com/SwiftShader/+/HEAD/docs/Index.md) (search summaries).
- Earlier report [MEDIDO]: in the 4-vCPU container, 4 parallel processes gave only ~2.8× the single-process rate, "because SwiftShader already uses several threads inside each process".

### Inferences
**Likely causes, ranked [inference, none yet tested on the runner]:**
1. **Half the CPUs plus oversubscription.** 2 vCPU host 2 multi-threaded SwiftShader processes, Python PIL overlay (`alpha_composite` of 1080×1920 RGBA per frame) and x264 `-preset medium` at 1080×1920. In the container, 4 processes on 4 vCPU scaled only 2.8×. On 2 vCPU, 2 processes may scale ~1× or worse.
2. **Different browser/GL stack.** Chrome stable on the ubuntu-26.04 image against Chrome for Testing in the container. It may pick a different ANGLE backend, and there is no log of `UNMASKED_RENDERER_WEBGL` to prove which is used.
3. **Image-level factors:** CPU model and clock of the runner VM, and JPEG `toDataURL` encoding plus base64 transfer over CDP (~20 ms locally, possibly more on a slow CPU).

**Experiment matrix, one `workflow_dispatch` job (`bench.yml`) [inference]:**
- Renders the same 60 frames of 0012 and logs:
  - `nproc`, `lscpu` model name, total RAM;
  - `UNMASKED_RENDERER_WEBGL` / `UNMASKED_VENDOR_WEBGL` from the page, plus `navigator.hardwareConcurrency`;
  - browser version;
  - ms per frame per process, and wall time for the batch.
- Matrix:
  - browser ∈ {runner Google Chrome, Playwright Chromium pinned via `npx playwright install chromium`, Chrome for Testing pinned via `@puppeteer/browsers`};
  - `RENDER_WORKERS` ∈ {1, 2};
  - encoder ∈ {x264 medium inline, write frames to disk and encode afterwards with `-preset veryfast`/`faster`}.
- Cost: about 12 cells × ~3 min ≈ 40 min of runner time, once.

**Expected decision rules [inference]:**
- If Playwright Chromium is much faster than Google Chrome, pin it. That also gives reproducible pixels (fact 5).
- If `RENDER_WORKERS=1` matches or beats 2, use 1 on CI.
- If inline encoding hurts, render first and encode after, or drop to `-preset faster` with CRF adjusted to keep size and quality. Check with SSIM/VMAF on 3 stills.
- Then add the lean pipeline (−35% per frame measured in the container).

**Structural options if 2 vCPU stays too slow [inference]:**
- (a) **Make the repo public.** That gives 4 vCPU and unlimited free standard-runner minutes, which also fixes fact 3. But releases, scripts and unreleased episodes become public before the owner posts them. Mitigation: keep episodes and releases in a separate private repo, or upload outputs to a private store. This is a product and privacy decision for the owner.
- (b) **Split each language's render across matrix jobs** (frame ranges 0–N/2 and N/2–N on separate runners, then a join job that concatenates with ffmpeg `concat` and no re-encode, or encodes once). Same total minutes, half the wall time. It does not help the minutes budget.
- (c) **Render locally or on a free self-hosted runner** (self-hosted runners do not consume GitHub-hosted minutes). That needs an always-on machine.
- **Budget arithmetic:** ~168 min/day ≈ 5,000 min/month against 2,000 (Free) or 3,000 (Pro) included for private repos. The pipeline only fits with roughly a 2.5–3.5× reduction, which the CPU fix plus the lean pipeline might deliver (unverified), or with option (a) or (c).

### Gaps
- No official GitHub or Chromium document quantifies SwiftShader throughput on 2 against 4 vCPU runners. The cause of the 7–9× gap remains untested.
- I could not fetch the Chrome developer blog or Chromium SwiftShader docs in full (host blocked), so exact current flag recommendations for Chrome ≥ 130 headless are from search summaries.
- I could not read the account's GitHub plan or remaining minutes.

## 6. Post-mortem and learning loop: bug ledger, bug → test, escaped-defect rate

### Takeaway
Every defect the owner reports is an **escaped defect** and gets a ledger entry, a red test (torture timeline, lint rule or mutant) seen failing on the shipped engine, then a fix. Track escape rate per week with the standard formula, and break it down by "which layer should have caught it". The goal is not zero bugs but zero repeats: a bug class that escapes twice means a missing or mis-tuned check, never "more research".

### Cited Findings
- Defect escape rate = post-release defects ÷ (pre-release + post-release defects) × 100. Worked example: 46 caught before release and 4 found within 30 days give 8% — [DZone: measuring defect escape rate](https://dzone.com/articles/how-to-measure-defect-escape-rate-to-keep-bugs-out); [software.com: escaped defects](https://www.software.com/engineering-metrics/escaped-defects).
- GitLab's handbook counts escapes as production bugs labelled `type::bug`. Its broad definition gives roughly 5–10%, while a test-failure-only definition would likely show 20–40%. Counts ignore severity, so classify by severity too — [GitLab handbook commit](https://gitlab.com/gitlab-com/content-sites/handbook/commit/1d0a116e); [dev.to: reducing defect escape rate](https://dev.to/beefedai/reducing-defect-escape-rate-metrics-and-root-cause-strategies-39dg) (search summaries).
- Sea of Thieves' approach made test writing cheap for everyone and ran a core set before each check-in — [GDC Vault](https://gdcvault.com/play/1026366/Automated-Testing-of-Gameplay-Features).
- [repo] `knowledge/learnings.md` already logs owner feedback (e.g. 2026-12-05: freezing/jolting, walking through furniture). It is prose, not linked to tests. Bugs reported 05/12 (barbell scale, sign cut in half) and in episode 3 (arm through body, runs in place) came back in later episodes, per the earlier report.

### Inferences
**Bug ledger `qa/bugs.csv` (one row per report) [inference]:**
- Columns: `id, reported (date), episode, lang, t (s), symptom (owner's words), class (body-clip | locomotion | face-framing | caption | audio | prop-scale | sign | timing | script), severity (S1 visible to any viewer / S2 noticeable / S3 nitpick), layer_that_should_have_caught (lint | qa-state | preview | postcheck | golden | human), test_id, fix_commit, verified_on (episodes re-checked), repeat_of (id or empty)`.

**Workflow for each report [inference]:**
1. Reproduce at the exact t with `stills_debug.mjs` from the frozen timeline.
2. Write the torture timeline or lint rule or mutant, and **see it fail on the shipped commit**. Record the failing output in the PR.
3. Fix.
4. See it pass, and see that the other 12 episodes and the torture corpus are still green.
5. Close the ledger row.
- A PR that touches `engine3d/` without a `test_id` for its bug is rejected by a CI check that greps the PR body. This is cheap discipline.

**Metrics, posted weekly into `knowledge/learnings.md` [inference]:**
- **Escape rate** = owner-reported defects ÷ (defects caught by lint/QA/preview/postcheck + owner-reported) over the week.
- **Repeat rate** = rows with `repeat_of` set.
- **Gate yield** per layer (what each stage caught).
- **False-positive rate** per check (flags the owner or developer waived).
- Targets: escape rate trending under ~10% within a month; **repeat rate 0**. These are engineering goals, not sourced benchmarks. A repeat triggers a 15-minute written post-mortem: why the existing check missed it (threshold? sampling rate? wrong layer?) and the change made.

**Owner feedback channel on the phone [inference]:**
- Use an issue template "Bug in episode" with episode, language, timestamp and a one-line description. Optionally a screenshot.
- Each issue auto-adds a row to `bugs.csv` via a small workflow. The owner already uses GitHub on the phone for releases, so no new tool is needed.

### Gaps
- No public source ties escape rate specifically to a "one regression test per bug" policy, or gives escape-rate norms for media or animation pipelines. The targets above are inferences.

## 7. Staged rollout plan for this project (stage, change, tests that must pass, rollback)

### Takeaway
Order by risk:
1. Protect what exists: budget, reversibility, baselines.
2. Build the gates, in shadow mode first.
3. Fix animation and camera bugs under the gates.
4. Change the runner and browser config, proven pixel-equivalent or approved.
5. Lean render pipeline.
6. Lighting look.
7. City set.

Each stage is behind a flag or a pinned version, canaried on a re-render plus one new episode, and has a one-line rollback.

### Cited Findings
- Golden baselines with triage and multiple approved images (Chromium Gold); disable noisy features when capturing (Unreal); core set per change and full set remotely (Sea of Thieves) — sources in sections 1 and 4.
- Earlier report [MEDIDO]: lean pipeline 517 → 334 ms per frame (−35%); 4-process batch −27%; look presets add 0–70 ms; the city costs pixels, not objects; proposed ceiling ≤ 400 ms per frame.
- [repo] Facts 1–8 at the top of this note.

### Inferences
Rollout table [inference]. "Must pass" lists what is added at that stage; every stage also needs everything from earlier stages to stay green.

| Stage | What changes | Must pass before it reaches a published episode | Rollback |
|---|---|---|---|
| **0. Safety net (no visual change)** | (a) Check the GitHub plan and remaining minutes, and decide public vs private and self-hosted (fact 3). (b) Publish as **draft** releases with re-render tags `-r2` and never `gh release delete`. (c) Upload timeline, plan, contact sheet and logs as artifacts (`retention-days: 14`). (d) Log `nproc`, CPU model, browser version, `UNMASKED_RENDERER_WEBGL` and ms per frame per worker. (e) **Freeze TTS** per episode (hash cache, committed or kept as release assets). (f) **Capture golden stills of all 12 published episodes and the torture timelines at 540×960 with the CURRENT engine and the CURRENT CI browser**, before anything changes. (g) Create `qa/bugs.csv` and back-fill it from known reports. | Workflow still produces the same MP4 (same duration; golden stills of the new run equal to (f)). Draft release visible and playable on the owner's phone | Revert the workflow commit |
| **1. Lint (blocking) + post-render checks** | `lint_episode.py` passes A+B (schema, acts/marks from the engine's exported list, bilingual parity, words/s, caption width ≤ 888 px, hook-banner fit); ffprobe/blackdetect/freezedetect/ebur128/silencedetect; ASR round-trip as **warn** | All 12 published episodes lint-clean, or each failure confirmed as a real defect and listed in the ledger; mutants (bad act name, 1040-px caption, missing PT line, silent line) all fail | Set the job to `continue-on-error: true` |
| **2. Engine-state QA in shadow mode → blocking** | The 11 checks + **caption-vs-face** + per-check mutants; contact sheet; preview render (270×480/10 fps) attached to the draft | Shadow: run on 12 episodes and the torture corpus for ≥ 3 daily runs; each check **fails on its known bug** (0012 t≈20 hair on face, t≈45 cut-off fist, episode 3 arm-through-body, chase run-in-place); false positives triaged to ~0. Then flip the checks to blocking one by one | Per-check `mode: warn` in `qa/config.json` |
| **3. Animation and camera fixes** (distance-locked run, θ face gate, self-occlusion, contact slots, push in real metres, 180°/30° rules) | Engine logic only, behind `engine: v3` per episode (default stays v2) | All blocking checks green on the torture corpus and all 12 episodes under v3. Golden diff against stage 0 **expected** only on frames the fix should change; everything else identical. Canary: re-render 0012 (not published) + one new episode with `engine: v3` → owner OKs both previews | Set the default back to `v2`; per-episode pin |
| **4. Runner/browser/speed config** | Pin the browser (Playwright Chromium or Chrome for Testing at a fixed version), choose `RENDER_WORKERS`, encode-after-render or faster x264 preset; optionally split frame ranges across jobs | Bench matrix logged; chosen config ≥ 2× faster on CI. Golden stills against stage 0 or 3: identical, or FLIP/SSIM within tolerance with **error maps reviewed and approved as new baselines** (a browser change is allowed to move pixels slightly; it must not move geometry). Engine-state QA results identical (geometry is browser-independent) | Env var `CHROME_PATH`/`RENDER_WORKERS` back to the old values |
| **5. Lean render pipeline + 4-tap PCF** | `pipeline: lean` flag in `render3d`/`world.js` | SSIM ≥ 0.95 at 540×960 against the classic pipeline on all golden stills; 1:1 crops show no jaggies or hair acne; ms per frame ≤ 0.75× classic on the CI bench; QA green; canary as in stage 3 | Flag back to `classic` (keep classic code ≥ 2 weeks) |
| **6. Lighting look presets** | `look: day/golden/night` per episode, default `classic` | **Character ID masks identical** between looks (look must not move anything); face luminance checks (night faces not black); ≤ 0.5% blown non-emissive pixels; ms per frame within the ≤ 400 ms ceiling; owner OKs the golden-hour canary on the phone | Episode's `look` back to `classic` |
| **7. City set v1, then full city** | New `set: town` with a data map; existing sets untouched | `qa_signs`/`qa_scale`/route checks green; ms per frame ≤ 400; per-location golden stills created **as new baselines** (no old baseline exists, so a human approves the first contact sheet); old sets' golden stills unchanged (the city code did not leak into them) | Episodes use the old `set` values; `town` stays opt-in |

**Ordering rationale [inference]:**
- **Stage 0 before everything.** Baselines must be captured before any change, or there is nothing to diff against. Draft releases and no-delete make every later mistake reversible. The minutes budget could stop the whole pipeline regardless of quality.
- **Gates (1–2) before fixes (3).** A test written after the fix proves nothing (earlier report). Shadow mode avoids blocking the daily queue on uncalibrated thresholds.
- **Speed config (4) before the lean pipeline (5).** Changing the browser moves pixels. Doing it alone gives a clean golden comparison, and doing it together with the lean pipeline would make diffs unattributable. It also settles whether the runner is CPU-bound before tuning shaders.
- **One visual change per stage**, each with its own flag. If two flags change at once and something breaks, bisect by flipping one flag back.
- **Daily output never stops.** The queue stays on the default (old) path until a stage's canary is approved. Only the canary episodes use new flags.

### Gaps
- None of these stages has been run. All time savings except the container measurements from the earlier report are estimates.
- Whether the owner prefers drafts, a `/approve` comment, or simply posting as the approval was not asked. It is a process choice to confirm with him (ideally as a multiple-choice question, per his stated preference).
- Whether making the repo public is acceptable (privacy of unreleased episodes) is an owner decision, not a technical one.
