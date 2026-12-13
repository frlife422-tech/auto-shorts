# Pre-flight: risks checked before posting (2026-12-12)

Each item says what can go wrong, what protects us now, and what is still open.
Status checked 2026-12-12; platform rules change, so re-check the links each quarter.

## Rights and platform rules

| Risk | Status | Protection / action |
|---|---|---|
| Music copyright claim | Low | All beds come from `tools/make_music.py` (our own generated loops). Never add store or trending music to the master file. |
| Voices / SFX licence | Covered | Made on the ElevenLabs Starter plan (paid), which carries a commercial licence. The free plan does not: never generate final audio on a free account. [ElevenLabs help](https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform) |
| 3D assets licence | Covered | Quaternius characters + UAL mocap and Poly Haven models/textures are CC0. Fonts and posters are our own; brands on shelves are made up. |
| YouTube "altered or synthetic" label | Not required | The rule targets *realistic* content; YouTube lists clearly unrealistic animation as exempt. Tick it only if a video ever shows a real person, place or event. [YouTube help 14328491](https://support.google.com/youtube/answer/14328491) |
| TikTok AI label | Recommended ON | TikTok requires the label for *realistic* AI images/audio/video and may auto-label (then it can't be removed). The voices are AI, so switch "AI-generated content" on: it's harmless and avoids a dispute. [TikTok help](https://support.tiktok.com/en/using-tiktok/creating-videos/ai-generated-content) |
| YouTube "inauthentic content" (mass-produced / repetitive) demonetization, channel-wide | Medium (our biggest platform risk) | It hits near-identical templated videos. Every episode needs its own story, set changes, new jokes and varied shots. Don't reuse the same intro or end card on every video; rotate the five sets; no reuploads of the same cut. [YouTube help 1311392](https://support.google.com/youtube/answer/1311392), [Tubefilter](https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/) |
| Reposting someone else's watermark | Covered | Upload the clean master to every platform, never a file downloaded from another platform. |
| Someone grabs a video from the public repo and posts it first | Fixed | Renders on the `renders` branch are encrypted (`render_pub.pem`, see `tools/blender/pro/get_renders.py`); final episodes go to DRAFT releases (owner only). |

## Pipeline

| Risk | Protection |
|---|---|
| Characters floating, sinking, passing through each other or the set; camera inside a wall; head cut or face hidden | `QA=only` / `QA=1` on `clip.py` runs `qa_scene.py` (writes `qa.json`). |
| Wrong size/fps, >3 min, black or frozen frames, missing audio, too quiet/loud, clipped peaks | `python3 tools/qa_video.py video.mp4 --strict` before every release. |
| Loudness differs between videos / clipping after platform transcode | `tools/loudnorm2.py`: two-pass to −14 LUFS, true peak ≤ −1.5 dBTP; called by `render.py`, `render3d.py` and `intro_edit.py`. The old episodes peaked at 0.0 dBTP. |
| Repo grows forever from committed mp4s | `renders` is one history-less commit (force-pushed), collect jobs serialized. |
| Same random layout looks different on each run | Generators are seeded (`random.Random(sum(map(ord, kind)))`), never `hash()`. |
| Render-farm chunk failing | Each 12-frame chunk is its own runner; a failed chunk can be re-run alone. Asset cache key = hash of `fetch_assets.py`. |
| Hair glTF placeholder spheres, quaternion rotation silently ignored, UV-seam cracks under subdivision | Fixed in `chars.build()` / `attach()`; QA catches regressions. |

## Render cost (measured 2026-12-12)

- Intro run on GitHub (4-core runners, 100% res, 32 spp): 30–60 min per 12-frame chunk, i.e. 150–300 s per frame; supermarket is the heaviest set.
  The 83-chunk intro took ~3 h with 20 runners in parallel (the free concurrency limit).
- Locally (4 cores) one pizzeria frame: 145 s at 32 spp, 76 s with `PERF=fast` at 16 spp, ~11 s of it scene sync per frame.
  Side-by-side the 16-spp frame looks the same after the denoiser; flicker proxy (pixel difference between two noise seeds) 1.01 vs 0.87.
- A 75 s episode (1,800 frames) with `PERF=fast` 16 spp ≈ 40–70 runner-hours ≈ 2–3.5 h on 20 runners, per language
  (PT needs its own lip sync, so its frames differ). Public repo = Actions minutes are free; the limit is time, not money.
  Render the next day's episode overnight, and keep `PERF=fast` + 16 spp as the production setting.

## Still open

- Caption/UI safe zones for the new Blender episodes: keep text out of the bottom ~20% and right ~12% (TikTok/Reels/Shorts buttons). Add to `qa_video` once the episode compositor exists.
- Episode variety budget (shots, sets, gags) once the Blender episode engine is written.
