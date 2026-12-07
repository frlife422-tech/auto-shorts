"""Measure a reference short with numbers (look + editing), for the style bible.

  python tools/refs/measure.py video.mp4 OUTDIR

Writes OUTDIR/<name>.json and OUTDIR/<name>_sheet.jpg (one small frame per second, for study only).
Numbers (all at 720x1280 scale where a pixel size matters):
  duration, cuts (hard cuts per 10 s, shot length median), camera (static share, moving speed p50/p90),
  luma (mean, std, p2, p98), saturation (HSV S p50/p90), Lab chroma p90 of lit pixels, shadow tint (a*, b* of
  dark pixels), vignette (corner / centre luma), dark line share (ink), loudness (LUFS).
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

FPS = 15
W, H = 360, 640


def frames(path):
    cmd = ["ffmpeg", "-loglevel", "error", "-i", str(path), "-vf",
           f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    p.wait()


def srgb_to_lab(rgb):
    c = rgb / 255.0
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = lin @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    L = 116 * f[..., 1] - 16
    a = 500 * (f[..., 0] - f[..., 1])
    b = 200 * (f[..., 1] - f[..., 2])
    return L, a, b


def shift(a, b):
    """global translation between two grey frames (phase correlation), in pixels of this scale"""
    A, B = np.fft.fft2(a), np.fft.fft2(b)
    R = A * np.conj(B)
    R /= np.abs(R) + 1e-9
    r = np.fft.ifft2(R).real
    y, x = np.unravel_index(np.argmax(r), r.shape)
    if y > r.shape[0] // 2:
        y -= r.shape[0]
    if x > r.shape[1] // 2:
        x -= r.shape[1]
    return float(np.hypot(x, y)), float(r.max())


def main(path, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    name = Path(path).stem
    prev = None
    diffs, moves, conf = [], [], []
    stats = {k: [] for k in ("luma", "lstd", "p2", "p98", "s50", "s90", "c90", "sa", "sb", "vig", "ink")}
    thumbs = []
    win = np.outer(np.hanning(H // 4), np.hanning(W // 4))
    for i, f in enumerate(frames(path)):
        rgb = f.astype(np.float32)
        Y = (0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]) / 255
        # captions sit in the middle/lower band of these shorts: measure the look without rows 55-75 %
        mask = np.ones(H, bool)
        mask[int(H * 0.55):int(H * 0.75)] = False
        y = Y[mask]
        stats["luma"].append(y.mean()); stats["lstd"].append(y.std())
        stats["p2"].append(np.percentile(y, 2)); stats["p98"].append(np.percentile(y, 98))
        mx, mn = rgb.max(-1), rgb.min(-1)
        vis = mask[:, None] & (mx > 40)                        # ignore near-black pixels (noisy hue)
        s = ((mx - mn) / np.maximum(mx, 1))[vis]
        stats["s50"].append(np.percentile(s, 50)); stats["s90"].append(np.percentile(s, 90))
        L, a, b = srgb_to_lab(rgb[::4, ::4][mask[::4]])
        C = np.hypot(a, b)
        lit = L > 50
        stats["c90"].append(np.percentile(C[lit], 90) if lit.any() else 0)
        dark = (L > 3) & (L < 30)
        stats["sa"].append(a[dark].mean() if dark.sum() > 50 else np.nan)
        stats["sb"].append(b[dark].mean() if dark.sum() > 50 else np.nan)
        ch, cw = H // 6, W // 6
        corners = np.concatenate([Y[:ch, :cw].ravel(), Y[:ch, -cw:].ravel(), Y[-ch:, :cw].ravel(), Y[-ch:, -cw:].ravel()])
        centre = Y[H // 2 - ch:H // 2 + ch, W // 2 - cw:W // 2 + cw]
        stats["vig"].append(corners.mean() / max(centre.mean(), 1e-3))
        # ink: thin dark lines (black top-hat) that are also dark
        th = ndimage.grey_closing(Y, size=(5, 5)) - Y
        stats["ink"].append(float(((th > 0.12) & (Y < 0.3))[mask].mean()))
        g = ndimage.zoom(Y, 0.25, order=1) * win
        if prev is not None:
            diffs.append(float(np.abs(g - prev).mean()))
            m, c = shift(prev, g)
            moves.append(m * 4 * (1280 / H) * (FPS / 30))      # px per 1/30 s at 720x1280
            conf.append(c)
        prev = g
        if i % FPS == 0:
            thumbs.append(Image.fromarray(f).resize((135, 240)))
    dur = (len(diffs) + 1) / FPS
    d = np.array(diffs)
    med = ndimage.median_filter(d, size=9)
    cuts = np.where((d > 0.035) & (d > 4 * np.maximum(med, 0.004)))[0]
    # merge cuts closer than 4 frames (flash effects)
    keep = []
    for c in cuts:
        if not keep or c - keep[-1] > 4:
            keep.append(int(c))
    shots = np.diff([0] + keep + [len(d)]) / FPS
    mv = np.array(moves)
    nocut = np.ones(len(mv), bool)
    for c in keep:
        nocut[max(c - 1, 0):c + 2] = False
    mvn = mv[nocut]
    loud = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    lufs = None
    for line in loud.splitlines()[::-1]:
        if line.strip().startswith("I:"):
            lufs = float(line.split()[1])
            break
    r = lambda v: round(float(np.nanmedian(v)), 3)
    res = {
        "name": name, "duration": round(dur, 2),
        "cuts_per_10s": round(len(keep) / dur * 10, 2), "shot_median_s": round(float(np.median(shots)), 2),
        "cut_times": [round(c / FPS, 2) for c in keep],
        "cam_static_share": round(float((mvn < 0.5).mean()), 3) if len(mvn) else None,
        "cam_move_p50": round(float(np.percentile(mvn[mvn >= 0.5], 50)), 2) if (mvn >= 0.5).any() else 0,
        "cam_move_p90": round(float(np.percentile(mvn[mvn >= 0.5], 90)), 2) if (mvn >= 0.5).any() else 0,
        "luma_mean": r(stats["luma"]), "luma_std": r(stats["lstd"]), "luma_p2": r(stats["p2"]),
        "luma_p98": r(stats["p98"]), "sat_p50": r(stats["s50"]), "sat_p90": r(stats["s90"]),
        "lit_chroma_p90": r(stats["c90"]), "shadow_a": r(stats["sa"]), "shadow_b": r(stats["sb"]),
        "vignette": r(stats["vig"]), "ink_share": round(float(np.median(stats["ink"])), 4),
        "lufs": lufs,
    }
    (out / f"{name}.json").write_text(json.dumps(res, indent=1))
    cols = 10
    rows = max(1, (len(thumbs) + cols - 1) // cols)
    sheet = Image.new("RGB", (cols * 135, rows * 240))
    for k, t in enumerate(thumbs):
        sheet.paste(t, ((k % cols) * 135, (k // cols) * 240))
    sheet.save(out / f"{name}_sheet.jpg", quality=70)
    print(json.dumps(res))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
