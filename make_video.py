"""Render one episode.

  python make_video.py episodes/0001.json --lang en             # 3D (default)
  python make_video.py episodes/0001.json --lang pt --preview 8
  python make_video.py episodes/0001.json --engine 2d           # old 2.5D sprites
"""
import argparse
from pathlib import Path

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("episode", type=Path)
    ap.add_argument("--lang", default="en", choices=["en", "pt"])
    ap.add_argument("--engine", default="3d", choices=["3d", "2d"])
    ap.add_argument("--preview", type=float, help="only render N seconds")
    ap.add_argument("--start", type=float, default=0.0, help="preview start time (3d only)")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    out = a.out or Path("out") / f"{a.episode.stem}_{a.lang}{'_preview' if a.preview else ''}.mp4"
    if a.engine == "2d":
        from shorts.render import render_episode
        render_episode(a.episode, a.lang, out, a.preview)
    else:
        from shorts.render3d import render_episode_3d
        render_episode_3d(a.episode, a.lang, out, a.preview, a.start)
