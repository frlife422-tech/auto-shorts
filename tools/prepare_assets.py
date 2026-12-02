"""Cut the AI character sheets (4x2 grid on green) into aligned transparent sprites.

Sheet layout (from assets/raw/sheet_<name>.png):
  top row    = mouth closed: neutral, happy, angry, shocked
  bottom row = mouth open:   neutral, happy, angry, shocked

Output: assets/chars/<name>/<expression>_<closed|open>.png, all cropped with the
same box so that swapping closed/open never makes the character jump.
"""
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "assets" / "raw"
OUT = ROOT / "assets" / "chars"
EXPRESSIONS = ["neutral", "happy", "angry", "shocked"]
INSET = 8  # px trimmed from each cell edge to drop the black grid lines


def key_green(cell: np.ndarray) -> np.ndarray:
    """RGB uint8 -> RGBA uint8 with the green screen removed and edges despilled."""
    rgb = cell.astype(np.int16)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    other = np.maximum(r, b)
    spill = g - other
    alpha = np.full(r.shape, 255, dtype=np.int16)
    alpha[(g > 120) & (spill > 60)] = 0
    soft = (g > 100) & (spill > 25) & (spill <= 60)
    alpha[soft] = (255 * (60 - spill[soft]) / 35).astype(np.int16)
    g2 = np.where(spill > 0, other, g)  # despill: green never brighter than r/b
    out = np.stack([r, g2, b, alpha], axis=-1)
    return np.clip(out, 0, 255).astype(np.uint8)


def process(name: str) -> None:
    sheet = np.array(Image.open(RAW / f"sheet_{name}.png").convert("RGB"))
    h, w, _ = sheet.shape
    cw, ch = w // 4, h // 2
    cells = {}
    for row, mouth in enumerate(["closed", "open"]):
        for col, expr in enumerate(EXPRESSIONS):
            c = sheet[row * ch + INSET:(row + 1) * ch - INSET, col * cw + INSET:(col + 1) * cw - INSET]
            cells[f"{expr}_{mouth}"] = key_green(c)
    # one shared bounding box for every sprite of this character
    stack = np.stack([c[..., 3] for c in cells.values()]).max(axis=0)
    ys, xs = np.where(stack > 40)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    dest = OUT / name
    dest.mkdir(parents=True, exist_ok=True)
    for key, c in cells.items():
        Image.fromarray(c[y0:y1, x0:x1]).save(dest / f"{key}.png")
    print(f"{name}: {len(cells)} sprites, {x1 - x0}x{y1 - y0}px")


def backgrounds() -> None:
    dest = ROOT / "assets" / "bg"
    dest.mkdir(parents=True, exist_ok=True)
    for p in RAW.glob("bg_*.png"):
        im = Image.open(p).convert("RGB")
        scale = max(1080 / im.width, 1920 / im.height) * 1.15  # headroom for camera moves
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
        im.save(dest / f"{p.stem[3:]}.jpg", quality=92)
        print("bg:", p.stem[3:], im.size)


if __name__ == "__main__":
    for n in ["bix", "brutus"]:
        process(n)
    backgrounds()
