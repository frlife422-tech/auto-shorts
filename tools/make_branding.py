"""Render the profile picture and YouTube banner from the 3D engine.

  python tools/make_branding.py   -> branding/avatar.png, branding/youtube_banner.png
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from shorts.render3d import frames_3d  # noqa: E402

FONT = str(ROOT / "assets" / "fonts" / "InterDisplay-Black.otf")
work = ROOT / "build" / "branding"
work.mkdir(parents=True, exist_ok=True)


def shot(name, line, start, t=1.2):
    tl = {"fps": 30, "total": 3, "start": start, "lines": [{**line, "start": 0.0, "end": 3.0}],
          "mouth": {"bix": [0] * 91, "brutus": [0] * 91}, "beats": {"bix": [], "brutus": []}}
    p = work / f"{name}.json"
    p.write_text(json.dumps(tl))
    f = int(t * 30)
    return next(frames_3d(p, f, f + 1, workers=1))


two = shot("two", {"who": "brutus", "emo": "happy", "react": "happy", "act": "flex", "react_act": "shrug", "shot": "two"},
           {"bix": {"act": "shrug", "mark": "left"}, "brutus": {"act": "flex", "mark": "right"}})
two.save(work / "two.jpg")

# avatar: square crop around both heads, brand-yellow ring
W, H = two.size
side = int(W * 0.78)
left, top = (W - side) // 2, int(H * 0.40)
sq = two.crop((left, top, left + side, top + side)).resize((1080, 1080), Image.LANCZOS)
ring = Image.new("RGB", (1080, 1080), (255, 205, 0))
mask = Image.new("L", (1080, 1080), 0)
ImageDraw.Draw(mask).ellipse((40, 40, 1040, 1040), fill=255)
ring.paste(sq, (0, 0), mask)
ring.save(ROOT / "branding" / "avatar.png")

# banner 2560x1440 per language: yellow background, title on the left, characters on the right
# (the part every device shows is the centre 1546x423)
cw = int(W * 0.86)
chars = two.crop(((W - cw) // 2, int(H * 0.40), (W + cw) // 2, int(H * 0.40) + int(cw * 0.62))).resize((720, 446), Image.LANCZOS)
cm = Image.new("L", chars.size, 0)
ImageDraw.Draw(cm).rounded_rectangle((0, 0, chars.width, chars.height), 60, fill=255)
f1, f2 = ImageFont.truetype(FONT, 118), ImageFont.truetype(FONT, 62)
for lang, sub in (("en", "New episode every day"), ("pt", "Episódio novo todo dia")):
    ban = Image.new("RGB", (2560, 1440), (255, 205, 0))
    d = ImageDraw.Draw(ban)
    for i in range(0, 3200, 80):                       # subtle diagonal stripes
        d.line([(i, 0), (i - 600, 1440)], fill=(255, 196, 0), width=30)
    ban.paste(chars, (1340, 497), cm.filter(ImageFilter.GaussianBlur(2)))
    d.text((540, 560), "BIX & BRUTUS", font=f1, fill="white", stroke_width=12, stroke_fill="black")
    d.text((550, 740), sub, font=f2, fill="black")
    ban.save(ROOT / "branding" / ("youtube_banner.png" if lang == "en" else "youtube_banner_pt.png"))
print("ok")
