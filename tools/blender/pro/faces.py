"""Bix & Brutus blocky faces: high-res decals drawn in code (eyes, lids, brows, blush, mouth per viseme).

draw(who, emo='neutral', vis='rest', blink=0.0, look=(0, 0), talk=0.0) -> RGBA PIL image (S x S, transparent skin).
Visemes: rest M A E I O U F L (Preston-Blair style). Emotions: neutral happy angry sad shocked smug tired.
The face texture covers the head's front face; the head material composites it over the skin, so shading matches.
"""
import math
from PIL import Image, ImageDraw, ImageFilter

S = 1024          # output size
SS = 2            # supersampling
INK = (58, 30, 22, 255)

LOOK = {
    'bix': dict(eye_r=0.112, eye_x=0.30, eye_y=0.43, pupil=(52, 32, 20), lid_rest=0.42, lid_col=(226, 168, 128),
                brow=(74, 44, 28), brow_w=0.16, brow_h=0.042, brow_y=0.245, blush=0.55, mouth_y=0.77, mouth_w=0.19),
    'brutus': dict(eye_r=0.088, eye_x=0.31, eye_y=0.45, pupil=(40, 64, 96), lid_rest=0.12, lid_col=(214, 150, 112),
                   brow=(196, 156, 74), brow_w=0.17, brow_h=0.055, brow_y=0.29, blush=0.0, mouth_y=0.78, mouth_w=0.2),
}

# (width, open height, teeth_top, teeth_bottom, tongue, round) in units of mouth_w
VIS = {
    'rest': (1.0, 0.0, 0, 0, 0, 0), 'M': (0.9, 0.0, 0, 0, 0, 0),
    'A': (1.05, 0.95, 1, 0, 1, 0), 'E': (1.15, 0.45, 1, 1, 0, 0), 'I': (1.2, 0.28, 1, 1, 0, 0),
    'O': (0.66, 0.78, 0, 0, 1, 1), 'U': (0.46, 0.42, 0, 0, 0, 1), 'F': (0.85, 0.22, 1, 0, 0, 0),
    'L': (0.9, 0.6, 1, 0, 2, 0),
}

EMO = {   # brow angle (deg, + = inner end down = angry), brow lift, mouth corner lift, eye scale, pupil scale, extra lid
    'neutral': (0, 0.0, 0.0, 1.0, 1.0, 0.0), 'happy': (-6, 0.02, 0.32, 1.0, 1.0, 0.10),
    'angry': (22, -0.025, -0.22, 0.95, 1.0, 0.18), 'sad': (-18, 0.015, -0.3, 1.0, 1.0, 0.12),
    'shocked': (-8, 0.06, -0.05, 1.22, 0.62, -1.0), 'smug': (8, 0.0, 0.18, 1.0, 1.0, 0.22),
    'tired': (-4, -0.01, -0.08, 1.0, 1.0, 0.25),
}


def _p(v):
    return v * S * SS


def _eye(big, L, cx, cy, emo, blink, look, side):
    ang, lift, corner, esc, psc, xlid = EMO[emo]
    r = _p(L['eye_r']) * esc; ry = r * 1.08
    box = (cx - r, cy - ry, cx + r, cy + ry)
    if blink >= 0.95:   # fully closed: one curved lid line with a lash flick, no eye outline (read as empty circles)
        D = ImageDraw.Draw(big); w = int(r * 0.13); tilt = -(ang * 0.004) * r * side
        D.arc((cx - r * 0.95, cy - ry * 0.55 + tilt, cx + r * 0.95, cy + ry * 0.45 + tilt), 15, 165, fill=INK, width=w)
        ex = cx + side * r * 0.9; ey = cy + tilt
        D.line([(ex, ey), (ex + side * r * 0.22, ey - r * 0.16)], fill=INK, width=int(w * 0.8))
        return
    lay = Image.new('RGBA', big.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse(box, fill=(250, 248, 244, 255))
    d.ellipse((cx - r, cy - ry * 1.05, cx + r, cy + ry * 0.35), fill=(226, 222, 218, 255))   # top shade under the lid
    d.ellipse((cx - r * 0.98, cy - ry * 0.82, cx + r * 0.98, cy + ry * 0.99), fill=(250, 248, 244, 255))
    lx, ly = look; ir = r * 0.58 * psc
    ix, iy = cx + lx * r * 0.32, cy + ly * r * 0.25 + r * 0.06
    d.ellipse((ix - ir, iy - ir, ix + ir, iy + ir), fill=(*L['pupil'], 255))
    pr = ir * 0.52; d.ellipse((ix - pr, iy - pr, ix + pr, iy + pr), fill=(14, 10, 10, 255))
    hr = ir * 0.32; d.ellipse((ix + ir * 0.18, iy - ir * 0.62, ix + ir * 0.18 + hr * 1.3, iy - ir * 0.62 + hr * 1.3), fill=(255, 255, 255, 255))
    d.ellipse((ix - ir * 0.55, iy + ir * 0.25, ix - ir * 0.55 + hr * 0.6, iy + ir * 0.25 + hr * 0.6), fill=(255, 255, 255, 200))
    lid = 0.0 if xlid < 0 else min(1.0, L['lid_rest'] + xlid)
    lid = lid + (1 - lid) * blink
    if lid > 0.01:   # upper lid, clipped to the eye; angry tilts it down toward the nose
        top = cy - ry * 1.3; edge = cy - ry + 2 * ry * min(lid, 0.98)
        tilt = -(ang * 0.006) * r * side
        d.polygon([(cx - r * 1.3, top), (cx + r * 1.3, top), (cx + r * 1.3, edge + tilt), (cx - r * 1.3, edge - tilt)], fill=(*L['lid_col'], 255))
        d.line([(cx - r * 1.3, edge - tilt), (cx + r * 1.3, edge + tilt)], fill=INK, width=int(r * 0.12))
    mask = Image.new('L', big.size, 0); ImageDraw.Draw(mask).ellipse(box, fill=255)
    big.paste(lay, (0, 0), mask)
    D = ImageDraw.Draw(big)
    D.ellipse(box, outline=INK, width=int(r * 0.075))
    if blink < 0.95:
        D.arc((cx - r * 0.85, cy + ry * 0.62, cx + r * 0.85, cy + ry * 1.12), 25, 155, fill=(*INK[:3], 120), width=int(r * 0.05))


def _brow(d, L, cx, emo, side, talk):
    ang, lift, *_ = EMO[emo]
    if emo == 'smug' and side > 0: ang, lift = -10, lift + 0.04
    y = _p(L['brow_y'] - lift - 0.012 * talk)
    w, h = _p(L['brow_w']), _p(L['brow_h'])
    a = -math.radians(ang) * side
    pts = []
    for i in range(13):   # gently arched bar, thicker at the inner end
        t = i / 12; x = -w / 2 + w * t; arch = -h * 0.55 * math.sin(math.pi * t)
        th = h * (1.15 - 0.45 * (t if side > 0 else 1 - t))
        pts.append((x, arch - th / 2, x, arch + th / 2))
    top = [(p[0], p[1]) for p in pts]; bot = [(p[2], p[3]) for p in pts][::-1]
    poly = []
    for (x, yy) in top + bot:
        X = x * math.cos(a) - yy * math.sin(a); Y = x * math.sin(a) + yy * math.cos(a)
        poly.append((cx + X, y + Y))
    d.polygon(poly, fill=(*L['brow'], 255))


def _mouth(img, L, emo, vis, who):
    w0, h0, tt, tb, tongue, rnd = VIS[vis]
    corner = EMO[emo][2]
    cx, cy = _p(0.5), _p(L['mouth_y'])
    w = _p(L['mouth_w']) * w0; h = _p(L['mouth_w']) * h0
    lift = _p(L['mouth_w']) * corner * 0.55
    d = ImageDraw.Draw(img)
    if h < 1:   # closed: a curved line (pressed for M)
        pts = []
        for i in range(25):
            t = -1 + 2 * i / 24
            pts.append((cx + w * t, cy - lift * (t * t) + lift * 0.35))
        d.line(pts, fill=INK, width=int(_p(0.016 if vis == 'M' else 0.013)), joint='curve')
        r = _p(0.007)
        for x, y in (pts[0], pts[-1]): d.ellipse((x - r, y - r, x + r, y + r), fill=INK)
        return
    # open: top lip curve + bottom lip curve
    top, bot = [], []
    for i in range(41):
        t = -1 + 2 * i / 40
        env = (1 - t * t) ** (0.5 if rnd else 0.85)
        top.append((cx + w * t, cy - lift * t * t + lift * 0.3 - h * 0.28 * env))
        bot.append((cx + w * t, cy - lift * t * t + lift * 0.3 + h * 0.72 * env))
    poly = top + bot[::-1]
    mask = Image.new('L', img.size, 0); ImageDraw.Draw(mask).polygon(poly, fill=255)
    inner = Image.new('RGBA', img.size, (0, 0, 0, 0)); di = ImageDraw.Draw(inner)
    di.polygon(poly, fill=(74, 20, 22, 255))
    ymin = min(p[1] for p in top); ymax = max(p[1] for p in bot)
    if tt: di.rectangle((cx - w, ymin - 2, cx + w, ymin + max(_p(0.018), h * 0.2)), fill=(250, 250, 246, 255))
    if tb: di.rectangle((cx - w, ymax - max(_p(0.014), h * 0.16), cx + w, ymax + 2), fill=(240, 240, 236, 255))
    if tongue:
        ty = ymax - h * (0.22 if tongue == 1 else 0.5)
        di.ellipse((cx - w * 0.55, ty - h * 0.25, cx + w * 0.55, ty + h * 0.4), fill=(214, 92, 98, 255))
    img.paste(inner, (0, 0), mask)
    d.line(poly + [poly[0]], fill=INK, width=int(_p(0.011)), joint='curve')


def draw(who, emo='neutral', vis='rest', blink=0.0, look=(0.0, 0.0), talk=0.0):
    L = LOOK[who]
    big = Image.new('RGBA', (S * SS, S * SS), (0, 0, 0, 0))
    if L['blush']:
        bl = Image.new('RGBA', big.size, (0, 0, 0, 0)); db = ImageDraw.Draw(bl)
        for sx in (0.19, 0.81):
            r = _p(0.075); x, y = _p(sx), _p(0.63)
            db.ellipse((x - r * 1.2, y - r * 0.75, x + r * 1.2, y + r * 0.75), fill=(236, 110, 110, int(255 * 0.4 * L['blush'])))
        big = Image.alpha_composite(big, bl.filter(ImageFilter.GaussianBlur(_p(0.02))))
    d = ImageDraw.Draw(big)
    for side in (-1, 1):
        cx = _p(0.5 + side * (0.5 - L['eye_x'])); cy = _p(L['eye_y'])
        _eye(big, L, cx, cy, emo, blink, look, side)
        d = ImageDraw.Draw(big); _brow(d, L, cx, emo, side, talk)
    if who == 'brutus':   # nose bridge shadow + chin cleft hint: a tougher face
        d.line([(_p(0.5), _p(0.56)), (_p(0.5), _p(0.62))], fill=(*INK[:3], 70), width=int(_p(0.01)))
    else:
        d.arc((_p(0.47), _p(0.55), _p(0.53), _p(0.62)), 200, 340, fill=(*INK[:3], 90), width=int(_p(0.008)))
    _mouth(big, L, emo, vis, who)
    return big.resize((S, S), Image.LANCZOS)


if __name__ == '__main__':   # contact sheet: python3 faces.py out.png
    import sys
    rows = []
    for who in ('bix', 'brutus'):
        cells = [draw(who, e) for e in EMO] + [draw(who, 'neutral', v) for v in VIS] + [draw(who, blink=1.0)]
        if len(sys.argv) > 2: cells = [draw(who, e) for e in ('neutral', 'happy', 'angry', 'shocked')] + [draw(who, 'neutral', v) for v in ('A', 'E', 'O', 'F')]
        rows.append(cells)
    cs = 256 if len(sys.argv) < 3 else 420; sheet = Image.new('RGB', (cs * len(rows[0]), cs * 2), (0, 0, 0))
    skin = {'bix': (242, 198, 160), 'brutus': (232, 180, 140)}
    for r, (who, cells) in enumerate(zip(('bix', 'brutus'), rows)):
        for c, im in enumerate(cells):
            bg = Image.new('RGBA', (S, S), (*skin[who], 255)); bg.alpha_composite(im)
            sheet.paste(bg.convert('RGB').resize((cs - 6, cs - 6), Image.LANCZOS), (c * cs + 3, r * cs + 3))
    sheet.save(sys.argv[1] if len(sys.argv) > 1 else 'faces.png')
