"""Cover image (1080x1920) for one episode: a 3D frame from its best action moment + big title text.

  python tools/make_cover.py episodes/0003.json en    -> out/0003_en_cover.jpg
Needs build/<id>/timeline_<lang>.json, written when the episode is rendered.
Episode fields used: "cover" {lang: text} (falls back to "hook"), optional "cover_t" (seconds).
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from shorts.render3d import frames_3d  # noqa: E402

FONT = str(ROOT / "assets" / "fonts" / "InterDisplay-Black.otf")
ACTION = ("pushup", "flex", "jump", "flop", "plank", "shocked", "angry", "facepalm", "curl")


def pick_time(ep, tl):
    if "cover_t" in ep:
        return float(ep["cover_t"])
    for ln in tl["lines"]:
        if ln.get("act") in ACTION:
            return ln["start"] + 0.6 * (ln["end"] - ln["start"])
    return tl["lines"][len(tl["lines"]) // 2]["start"] + 0.5


def wrap(draw, text, font, width):
    lines, cur = [], ""
    for w in text.split():
        trial = (cur + " " + w).strip()
        if draw.textbbox((0, 0), trial, font=font)[2] > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    return lines + [cur]


def make_cover(ep_path: Path, lang: str) -> Path:
    ep = json.loads(ep_path.read_text())
    tl_path = ROOT / "build" / ep["id"] / f"timeline_{lang}.json"
    tl = json.loads(tl_path.read_text())
    t = pick_time(ep, tl)
    f = int(t * tl["fps"])
    img = next(frames_3d(tl_path, f, f + 1, workers=1)).convert("RGBA")

    # darken the top so the title pops
    shade = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for y in range(900):
        sd.line([(0, y), (img.width, y)], fill=(0, 0, 0, int(150 * (1 - y / 900))))
    img.alpha_composite(shade)

    text = (ep.get("cover") or ep["hook"])[lang].upper()
    d = ImageDraw.Draw(img)
    size = 132
    while size > 70:
        font = ImageFont.truetype(FONT, size)
        lines = wrap(d, text, font, img.width - 120)
        if len(lines) <= 4:
            break
        size -= 8
    y = 230
    for i, line in enumerate(lines):
        w = d.textbbox((0, 0), line, font=font)[2]
        fill = (255, 212, 0) if i == len(lines) - 1 else (255, 255, 255)   # last line in yellow
        d.text(((img.width - w) / 2, y), line, font=font, fill=fill, stroke_width=14, stroke_fill="black")
        y += int(size * 1.12)
    out = ROOT / "out" / f"{ep['id']}_{lang}_cover.jpg"
    out.parent.mkdir(exist_ok=True)
    img.convert("RGB").save(out, quality=92)
    return out


if __name__ == "__main__":
    print(make_cover(Path(sys.argv[1]), sys.argv[2]))
