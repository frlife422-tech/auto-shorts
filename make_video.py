"""Render one episode.

  python make_video.py episodes/0001.json --lang en
  python make_video.py episodes/0001.json --lang pt --preview 8
"""
import argparse
from pathlib import Path

from shorts.render import render_episode

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("episode", type=Path)
    ap.add_argument("--lang", default="en", choices=["en", "pt"])
    ap.add_argument("--preview", type=float, help="only render the first N seconds")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    ep_id = a.episode.stem
    out = a.out or Path("out") / f"{ep_id}_{a.lang}{'_preview' if a.preview else ''}.mp4"
    render_episode(a.episode, a.lang, out, a.preview)
