# Pro 3D pipeline (Blender + Cycles)

- Characters: Quaternius **Universal Base Characters** (CC0).
  - Loose clothes (hoodie, jeans, shorts) are one continuous shell grown from the skinned body, so they follow every animation. UV-seam duplicate vertices are merged first so the shell has no slits.
  - Tight clothes (Brutus's tank top) are painted on the body: a smoothed per-vertex distance field, thresholded in the shader, with a hem and raised-edge bump.
- Face: procedural shape keys on the sculpted head: `jaw` (lip sync), `blink`, `smile`, `brow_up`. Includes a mouth cavity and teeth. New keys default to 1.0 in this Blender build, so they are zeroed on creation.
- Motion: Quaternius **Universal Animation Library** (CC0), 43 motion-capture clips on the same skeleton. Includes idle, talking, sitting and talking, walk, jog, sprint, punch, hit and pick-up.
- `chars.py`: `build('bix'|'brutus')`, `load_clips()`, `play(arm, clip)`, `face(arm, frame, jaw=…, blink=…)`. Per-character proportions are baked into each clip's scale curves.
- `sets.py`: `apartment()`, a night apartment.
  - Poly Haven CC0 plaster and wood textures, from `assets/polyhaven`.
  - A real window opening onto a procedural skyline, with parallax.
  - Curtains, shelf with books, poster, couch, lamp, and gag props (pizza boxes, dumbbell).
- `clip.py -- out F0 F1 [pct] [spp]`: 3-shot test edit with cuts via timeline markers: two-shot push-in, Brutus close-up, Bix reaction. `STILL=20,55,85` renders stills only.
- Speed (4 CPU cores, 540×960, 20 spp, denoised): about 30 s per frame.
- Character assets are not committed. Set `QUAT=<dir>` to the unzipped packs (`universal-base-characters/…`, `universal-animation-library/…`). Download them from quaternius.itch.io (free).
