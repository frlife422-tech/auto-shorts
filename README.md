# auto-shorts: Bix & Brutus

Automatic animated shorts (61s+) for YouTube Shorts, TikTok and Instagram Reels.

- `episodes/NNNN.json`: one script per episode, with English and Portuguese lines.
- `make_video.py`: renders one episode, for example `python make_video.py episodes/0001.json --lang en`.
- `shorts/tts.py`: free voices through edge-tts, with word timings.
- `shorts/render.py`: background, talking sprites, camera moves, word-by-word captions and an end call to action.
- `tools/prepare_assets.py`: cuts the AI character sheets in `assets/raw/` into sprites.
- `.github/workflows/render.yml`: renders the next episode every day; the video is saved as a workflow artifact.

Characters: **Bix** (lazy, always broke) and **Brutus** (overconfident gym bro). The art was generated once with Higgsfield.
