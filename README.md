# auto-shorts: Bix & Brutus

Automatic animated shorts (61s+) for YouTube Shorts, TikTok and Instagram Reels.

- `episodes/NNNN.json`: one script per episode (English and Portuguese lines, plus actions, camera shots and music).
- `make_video.py`: renders one episode, for example `python make_video.py episodes/0001.json --lang en`.
- `engine3d/`: the blocky 3D world (Three.js, rendered in headless Chromium on the CPU). Fixed set: Bix's apartment with Brutus's gym corner.
- `shorts/render3d.py`: lip-sync tracks from the voices, parallel 3D render workers, captions, hook, call to action, music mix.
- `shorts/tts.py`: free voices through edge-tts, with word timings.
- `tools/make_music.py`: generates the royalty-free mood loops in `assets/music/` (gym, money, life, chill).
- `.github/workflows/render.yml`: renders the next episode every day; the video is saved as a workflow artifact.

## Episode script fields

Per line: `who` (bix/brutus), `emo` (neutral, happy, angry, shocked, sad), `react` (listener's face),
`act` (talk, idle, point, flex, curl, shrug, angry, shocked, jump, facepalm, sit, sit_eat, phone, plank, flop),
optional `mark` (left, right, center, couch, gym, floor, door, tv; the character walks there),
`react_act`, `react_mark`, `shot` (two, close, medium, low, wide, top) and `pause`.
Per episode: `start` (initial act/mark per character), `music` (file in `assets/music/`), `music_volume`.

Characters: **Bix** (lazy, always broke) and **Brutus** (overconfident gym bro).
