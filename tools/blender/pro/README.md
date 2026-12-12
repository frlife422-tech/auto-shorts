# Pro 3D pipeline (Blender + Cycles)

- Characters: Quaternius **Universal Base Characters** (CC0). Clothes are grown from the skinned body surface, so they follow every animation.
- Motion: Quaternius **Universal Animation Library** (CC0), 43 motion-capture clips on the same skeleton. Includes idle, talking, sitting and talking, walk, jog, sprint, punch, hit and pick-up.
- `chars.py`: `build('bix'|'brutus')`, `load_clips()`, `play(arm, clip)`. Per-character proportions are baked into each clip's scale curves.
- `clip.py`: test shot (apartment set, lights, DOF camera push-in). `lineup.py` / `probe.py`: stills.
- Assets are not committed. Set `QUAT=<dir>` to the unzipped packs (`universal-base-characters/…`, `universal-animation-library/…`). Download them from quaternius.itch.io (free).
