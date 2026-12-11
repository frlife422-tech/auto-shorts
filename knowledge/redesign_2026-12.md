# Channel redesign (December 2026)

Posting is paused until this format reaches the quality bar. The daily cron in `render.yml` is commented out.

## Decisions (user, 2026-12-11)
- **Format:** Bix & Brutus stay. Each short is an absurd story that escalates, told by one narrator, with short character lines. There is a new shot every 1–3 s and a new location every 3–5 s.
- **Look:** stylized cinematic 3D: rounded characters, big painted faces, soft light, shadows, depth of field, bloom and a film grade. Plain blocks are gone.
- **Voice:** A/B test of the free Kokoro TTS against ElevenLabs. Samples are on the `voicetest` branch and the user's verdict is pending.

## What the references taught (studied 2026-12-11)
- **Semigenius** (low-poly 3D): a single narrator escalates one premise. A walk race goes street → underwater → whale → bull run → wedding → old age. The location changes about every 2 s. Captions are big, uppercase, 1–3 words, with keywords in yellow.
- **Segment Zero** (3D history "built in code with Claude"): soft shadows, warm practical lights, snow, depth of field and POV shots. Cute round characters have 2D painted faces. The ending loops back to the first sentence.
- **"E se remynz?"** (PT-BR, 207k likes): an absurd tutorial, "what to do if your fridge starts following you". The second-person instruction format fits Portuguese very well.
- **Science in 8bit** (42M views in a month) and **engineeredwithin**: drawn-in-code visuals with camera moves (pull back, dolly zoom, crane) and satisfying sounds.
- **Tooling videos:**
  - HyperFrames (HTML → MP4, open source) and Bang Motion handle motion graphics.
  - Kokoro is an open-weight TTS that runs on a laptop and has PT-BR voices.
  - A Vox-explainer skill exists.
  - All of these point to the same direction: code-built visuals, which means low cost per video.

## Pipeline (prototype in `engine3d/cine/`)
1. `tools/blender/build_chars.py` (bpy) builds the bodies with a Skin modifier and subdivision, binds them to an armature with automatic weights, and exports `assets/{bix,brutus}.glb`.
2. `cine/chars.js` loads the GLB and adds an ink outline (inverted hull that follows the skin). The painted face is a canvas texture on a spherical cap attached to the head bone. `pose2()` drives the bones (pitch/roll/yaw from rest).
3. `cine/look.js` is the post chain: Unreal bloom → Bokeh depth of field → ACES output → grade (split-tone, S-curve, vignette, grain, chromatic fringe).
4. `cine/sets.js` has the apartment (night, lamp and moonlight), the street (golden hour), and the moon (Earth, stars, rocket).
5. `cine/anim.js` holds the shot list. Each shot is a pure function of t (pose + camera). Captions are drawn on a 2D canvas; a flash marks each location change.
6. `cine/render_anim.mjs` renders frames (~3.5 s per frame in SwiftShader). `stills.mjs` renders stills.

## Known gaps / next
- Lip sync for character lines (the mouth from the audio envelope, as in the old engine).
- More sets per episode (the format needs 6–10 locations). Build a reusable library: gym, supermarket, beach, office, space, underwater, desert, wedding hall.
- Secondary motion (spring-filtered poses), squash and stretch on impacts, motion blur on fast moves.
- Render speed: ~3.5 s/frame means a 60 s short takes ~1.7 h of render time. Profile it and consider half-res DOF or skipping DOF on wide shots.
