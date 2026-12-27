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
    'brutus': dict(tough=1, eye_r=0.088, eye_x=0.31, eye_y=0.45, pupil=(40, 64, 96), lid_rest=0.12, lid_col=(214, 150, 112),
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
    'neutral': (0, 0.0, 0.0, 1.0, 1.0, 0.0), 'happy': (-12, 0.035, 0.95, 1.04, 1.08, -0.02),
    'angry': (30, -0.045, -1.15, 0.96, 0.85, 0.20), 'sad': (-30, 0.045, -1.1, 1.06, 1.22, 0.10),
    'shocked': (-8, 0.075, -0.05, 1.22, 0.62, -1.0), 'smug': (10, -0.005, 0.5, 1.0, 1.0, 0.24),
    'tired': (-14, -0.012, -0.35, 1.0, 0.95, 0.34),
    # exaggerated set (comedy library)
    'suspicious': (8, 0.0, -0.04, 0.96, 0.85, 0.22), 'panic': (-24, 0.075, -0.3, 1.3, 0.34, -1.0),
    'scheming': (24, -0.028, 0.8, 1.0, 0.8, 0.30), 'rage': (34, -0.04, -0.38, 0.9, 0.7, 0.24),
    'shock_x': (-12, 0.095, -0.1, 1.42, 0.28, -1.0),
}

# per-emotion extras: brow/lid per side (side +1 = image right), forced gaze, mouth when not speaking, overlays
EXTRA = {
    'suspicious': dict(brow={1: (-16, 0.06), -1: (16, -0.02)}, lid={1: 0.0, -1: 0.3}, lidrest=0.3, look=(0.7, 0.05), mouth='flat_side'),
    'happy': dict(mouth='grin', low=0.24, lidrest=0.5), 'angry': dict(mouth='scowl', low=0.16), 'sad': dict(mouth='pout', tear=True, lidrest=0.7), 'shocked': dict(mouth='oh'), 'tired': dict(mouth='slack', low=0.10),
    'smug': dict(brow={1: (-16, 0.07)}, mouth='smirk', low=0.14, look=(0.55, 0.05)),
    'panic': dict(mouth='scream', sweat=True),
    'scheming': dict(look=(0.85, 0.12), mouth='evil', lidrest=0.3, low=0.22),
    'rage': dict(mouth='grit', flush=True, vein=True, lidrest=0.25),
    'shock_x': dict(mouth='drop', sweat=True),
}
# mouths that only show while the character is not speaking (open shapes use the VIS tuple layout)
MOUTH = {'scream': (1.0, 1.45, 1, 0, 1, 1), 'drop': (0.62, 1.5, 0, 0, 1, 1), 'grin': (1.32, 0.92, 1, 0, 1, 0), 'oh': (0.46, 0.72, 0, 0, 1, 1), 'slack': (0.58, 0.30, 0, 0, 1, 1), 'evil': (1.38, 0.50, 1, 1, 0, 0)}
# The official set every character of the cast must be able to play (neutral + 11)
CORE = ('happy', 'angry', 'sad', 'shocked', 'smug', 'tired', 'suspicious', 'panic', 'scheming', 'rage', 'shock_x')
TREMBLE = {'rage': 0.006, 'panic': 0.004}   # decal jitter amplitude (fraction of the face) used by scene.py


def _p(v):
    return v * S * SS


def _eye(big, L, cx, cy, emo, blink, look, side, pupil=1.0):
    ang, lift, corner, esc, psc, xlid = EMO[emo]
    psc *= pupil; xlid = EXTRA.get(emo, {}).get('lid', {}).get(side, xlid)
    if 'brow' in EXTRA.get(emo, {}) and side in EXTRA[emo]['brow']: ang = EXTRA[emo]['brow'][side][0]
    r = _p(L['eye_r']) * esc; ry = r * 1.08 * L.get('eye_a', 1.0)
    box = (cx - r, cy - ry, cx + r, cy + ry)
    if blink >= 0.95:   # fully closed: one curved lid line with a lash flick, no eye outline (read as empty circles)
        D = ImageDraw.Draw(big); w = int(r * 0.13); tilt = -(ang * 0.004) * r * side
        D.arc((cx - r * 0.95, cy - ry * 0.55 + tilt, cx + r * 0.95, cy + ry * 0.45 + tilt), 15, 165, fill=INK, width=w)
        ex = cx + side * r * 0.9; ey = cy + tilt
        D.line([(ex, ey), (ex + side * r * 0.22, ey - r * 0.16)], fill=INK, width=int(w * 0.8))
        _lashes(D, L, cx, cy + ry * 0.3, r, ry * 0.4, side, -1)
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
    lid = 0.0 if xlid < 0 else min(1.0, L['lid_rest'] * EXTRA.get(emo, {}).get('lidrest', 1.0) + xlid)
    lid = min(lid, 0.62 - EXTRA.get(emo, {}).get('low', 0.0)) if emo != 'neutral' else lid          # heavy-lidded faces must still show the pupil
    lid = lid + (1 - lid) * blink
    if lid > 0.01:   # upper lid, clipped to the eye; angry tilts it down toward the nose
        top = cy - ry * 1.3; edge = cy - ry + 2 * ry * min(lid, 0.98)
        tilt = -(ang * 0.006) * r * side
        d.polygon([(cx - r * 1.3, top), (cx + r * 1.3, top), (cx + r * 1.3, edge + tilt), (cx - r * 1.3, edge - tilt)], fill=(*L['lid_col'], 255))
        d.line([(cx - r * 1.3, edge - tilt), (cx + r * 1.3, edge + tilt)], fill=INK, width=int(r * 0.12))
    low = EXTRA.get(emo, {}).get('low', 0.0) * (1 - blink)
    if low: y = cy + ry - 2 * ry * low; q = r * 0.16; P = [(cx - r * 1.3 + 2.6 * r * i / 12, y - q * math.sin(math.pi * i / 12)) for i in range(13)]; d.polygon(P + [(cx + r * 1.3, cy + ry * 1.4), (cx - r * 1.3, cy + ry * 1.4)], fill=(*L['lid_col'], 255)); d.line(P, fill=INK, width=int(r * 0.09))          # cheek pushes the lower lid up
    mask = Image.new('L', big.size, 0); ImageDraw.Draw(mask).ellipse(box, fill=255)
    big.paste(lay, (0, 0), mask)
    D = ImageDraw.Draw(big)
    D.ellipse(box, outline=INK, width=int(r * 0.075))
    _lashes(D, L, cx, cy, r, ry, side, 1)
    if blink < 0.95:
        D.arc((cx - r * 0.85, cy + ry * 0.62, cx + r * 0.85, cy + ry * 1.12), 25, 155, fill=(*INK[:3], 120), width=int(r * 0.05))


def _lashes(D, L, cx, cy, r, ry, side, up):
    n = L.get('lash', 0)
    if not n or not side: return
    D.arc((cx - r * 1.02, cy - ry * 1.04, cx + r * 1.02, cy + ry * 1.04), 200 if up > 0 else 20, 340 if up > 0 else 160, fill=INK, width=int(r * 0.13))
    for i in range(n):
        a = math.radians(18 + 24 * i); x, y = cx + side * r * math.cos(a), cy - up * ry * math.sin(a); k = 0.34 - 0.05 * i
        D.line([(x, y), (x + side * r * k * math.cos(a * 0.7), y - up * r * k * (0.35 + math.sin(a) * 0.7))], fill=INK, width=int(r * 0.095))


def _brow(d, L, cx, emo, side, talk):
    if not side: return                                       # a middle eye has no brow of its own
    ang, lift, *_ = EMO[emo]
    bs = EXTRA.get(emo, {}).get('brow', {})
    if side in bs: ang, lift = bs[side][0], lift + bs[side][1]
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
    if L.get('bushy'):                                        # stray hairs along the top edge
        for i in range(1, 12, 2):
            x, yy = pts[i][0], pts[i][1]; X = x * math.cos(a) - yy * math.sin(a); Y = x * math.sin(a) + yy * math.cos(a); d.line([(cx + X, y + Y + h * 0.3), (cx + X + side * h * 0.5, y + Y - h * 0.65)], fill=(*L['brow'], 255), width=int(h * 0.36))


def _mouth(img, L, emo, vis, who):
    over = EXTRA.get(emo, {}).get('mouth') if vis in ('rest', 'M') else None
    w0, h0, tt, tb, tongue, rnd = MOUTH.get(over) or VIS['rest' if over else vis]
    corner = EMO[emo][2]
    cx, cy = _p(0.5), _p(L['mouth_y'])
    w = _p(L['mouth_w']) * w0; h = _p(L['mouth_w']) * h0
    lift = _p(L['mouth_w']) * corner * (0.55 if over or h0 == 0 else 0.30)                    # speech shapes keep only a hint of the mood
    d = ImageDraw.Draw(img); lips = L.get('lips'); lw_ = 2.6 if lips else 1.0; ink = (*lips, 255) if lips else INK
    if over == 'grit':   # clenched teeth: wide flat box, teeth rows, tooth gaps, corners pulled down
        ww, hh = w * 1.1, _p(L['mouth_w']) * 0.36; y0 = cy - hh * 0.5 + _p(0.01)
        box = [(cx - ww, y0 + hh * 0.25), (cx - ww * 0.8, y0), (cx + ww * 0.8, y0), (cx + ww, y0 + hh * 0.25),
               (cx + ww, y0 + hh * 0.85), (cx + ww * 0.8, y0 + hh), (cx - ww * 0.8, y0 + hh), (cx - ww, y0 + hh * 0.85)]
        d.polygon(box, fill=(250, 250, 244, 255))
        lw = int(_p(0.006)); d.line([(cx - ww, y0 + hh * 0.52), (cx + ww, y0 + hh * 0.52)], fill=(*INK[:3], 200), width=lw)
        for k in range(-3, 4):
            x = cx + k * ww / 3.6; d.line([(x, y0 + 2), (x, y0 + hh - 2)], fill=(*INK[:3], 150), width=lw)
        d.line(box + [box[0]], fill=INK, width=int(_p(0.011)), joint='curve')
        return
    if over in ('side_smile', 'flat_side', 'smirk'):   # one-sided: a closed line hooked up (smile) or tilted (doubt) on one side
        pts = []
        for i in range(25):
            t = -1 + 2 * i / 24
            if over == 'smirk': y = cy + _p(L['mouth_w']) * (0.10 - 0.62 * max(0, (t + 0.35) / 1.35) ** 1.7)
            elif over == 'side_smile': y = cy - _p(L['mouth_w']) * 0.32 * max(0, t) ** 2.2 + _p(0.004) * t
            else: y = cy + _p(L['mouth_w']) * 0.06 * t
            pts.append((cx + w * 0.8 * t + (w * 0.18 if over == 'side_smile' else w * 0.12), y))
        if lips: d.line(pts, fill=ink, width=int(_p(0.03)), joint='curve')
        d.line(pts, fill=INK, width=int(_p(0.014 if not lips else 0.008)), joint='curve')
        r = _p(0.0075)
        for x, y in (pts[0], pts[-1]): d.ellipse((x - r, y - r, x + r, y + r), fill=INK)
        if over in ('side_smile', 'smirk'):   # dimple on the raised corner
            x, y = pts[-1]; d.arc((x - r * 3, y - r * 3.5, x + r * 2, y + r * 2.5), 300, 60, fill=INK, width=int(r))
        return
    if h < 1:   # closed: a curved line (pressed for M)
        pts = []
        for i in range(25):
            t = -1 + 2 * i / 24
            pts.append((cx + w * t, cy - lift * (t * t) + lift * 0.35))
        if lips:                                              # full lips: a coloured band, thicker in the middle, under the mouth line
            up = [(x, y - _p(0.022) * (1 - abs(2 * i / 24 - 1) ** 2)) for i, (x, y) in enumerate(pts)]; dn = [(x, y + _p(0.028) * (1 - abs(2 * i / 24 - 1) ** 2)) for i, (x, y) in enumerate(pts)]; d.polygon(up + dn[::-1], fill=ink)
        d.line(pts, fill=INK, width=int(_p(0.016 if vis == 'M' else 0.013) * (0.6 if lips else 1)), joint='curve')
        r = _p(0.007)
        for x, y in (pts[0], pts[-1]): d.ellipse((x - r, y - r, x + r, y + r), fill=INK)
        if over in ('scowl', 'pout'): y = cy + lift * 0.35 + _p(0.052); d.arc((cx - w * 0.42, y - _p(0.02), cx + w * 0.42, y + _p(0.028)), 200, 340, fill=(*INK[:3], 170), width=int(_p(0.009)))          # crease under the lip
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
    if L.get('fangs'):                                        # a row of pointed teeth above, two below
        n = L['fangs']; s_ = 2 * w / n; fh = max(_p(0.03), h * 0.34)
        for i in range(n): x = cx - w + s_ * i; di.polygon([(x + s_ * 0.1, ymin - 4), (x + s_ * 0.9, ymin - 4), (x + s_ * 0.5, ymin + fh)], fill=(250, 250, 240, 255))
        for i in (1, n - 2): x = cx - w + s_ * i; di.polygon([(x + s_ * 0.2, ymax + 4), (x + s_ * 0.8, ymax + 4), (x + s_ * 0.5, ymax - fh * 0.8)], fill=(250, 250, 240, 255))
        tt = tb = 0
    if tt:
        th_ = max(_p(0.018), h * 0.2); di.rectangle((cx - w, ymin - 2, cx + w, ymin + th_), fill=(250, 250, 246, 255))
        if L.get('gold'): di.rectangle((cx + w * 0.2, ymin - 2, cx + w * 0.42, ymin + th_), fill=(232, 178, 58, 255))
        if L.get('gap'): di.rectangle((cx - w * 0.05, ymin - 2, cx + w * 0.05, ymin + th_), fill=(74, 20, 22, 255))
        if L.get('braces'): di.line([(cx - w, ymin + th_ * 0.5), (cx + w, ymin + th_ * 0.5)], fill=(150, 160, 175, 255), width=max(2, int(th_ * 0.28)))
    if tb: di.rectangle((cx - w, ymax - max(_p(0.014), h * 0.16), cx + w, ymax + 2), fill=(240, 240, 236, 255))
    if tongue:
        ty = ymax - h * (0.22 if tongue == 1 else 0.5)
        di.ellipse((cx - w * 0.55, ty - h * 0.25, cx + w * 0.55, ty + h * 0.4), fill=(214, 92, 98, 255))
    img.paste(inner, (0, 0), mask)
    if lips: d.line(poly + [poly[0]], fill=ink, width=int(_p(0.034)), joint='curve')
    d.line(poly + [poly[0]], fill=INK, width=int(_p(0.011 if not lips else 0.007)), joint='curve')


def _under(big, L):
    """Skin features that lie under the eyes and the mouth: age lines, bags, freckles, stubble, blemishes, mask, tan."""
    d = ImageDraw.Draw(big); sk = L['lid_col']; dark = tuple(int(c * 0.72) for c in sk); ey, ex, er = L['eye_y'], 0.5 - L['eye_x'], L['eye_r']
    if L.get('mask'):                                         # cosmetic clay mask, holes left for the eyes and the mouth
        m = Image.new('L', big.size, 0); dm = ImageDraw.Draw(m); dm.rounded_rectangle((_p(0.05), _p(0.09), _p(0.95), _p(0.96)), _p(0.2), fill=255)
        for s_ in (-1, 1): x = 0.5 + s_ * ex; dm.ellipse((_p(x - er * 1.5), _p(ey - er * 1.55), _p(x + er * 1.5), _p(ey + er * 1.45)), fill=0)
        dm.ellipse((_p(0.5 - L['mouth_w'] * 1.45), _p(L['mouth_y'] - 0.085), _p(0.5 + L['mouth_w'] * 1.45), _p(L['mouth_y'] + 0.095)), fill=0); big.paste(Image.new('RGBA', big.size, (*L['mask'], 255)), (0, 0), m)
    if L.get('stubble'):                                      # soft beard shadow from the ears down, open around the mouth
        m = Image.new('L', big.size, 0); dm = ImageDraw.Draw(m); dm.rectangle((0, _p(0.66), _p(1), _p(1)), fill=int(255 * L['stubble'])); dm.rectangle((0, _p(0.45), _p(0.09), _p(1)), fill=int(255 * L['stubble'])); dm.rectangle((_p(0.91), _p(0.45), _p(1), _p(1)), fill=int(255 * L['stubble']))
        big.paste(Image.new('RGBA', big.size, (*L['brow'], 255)), (0, 0), m.filter(ImageFilter.GaussianBlur(_p(0.03)))); d = ImageDraw.Draw(big)
    if L.get('age'):
        a = int(210 * L['age']); w = int(_p(0.007)); c = (*dark, a)
        for i, yy in enumerate((0.09, 0.135)): d.arc((_p(0.25 + 0.03 * i), _p(yy), _p(0.75 - 0.03 * i), _p(yy + 0.07)), 205, 335, fill=c, width=w)
        for s_ in (-1, 1):
            x = 0.5 + s_ * ex
            for k in (-1, 0, 1): d.line([(_p(x + s_ * er * 1.12), _p(ey + k * 0.012)), (_p(x + s_ * er * 1.42), _p(ey + k * 0.032))], fill=c, width=w)
            d.arc((_p(x - er * 0.95), _p(ey + er * 0.65), _p(x + er * 0.95), _p(ey + er * 1.55)), 25, 155, fill=c, width=w)
            x = 0.5 + s_ * (L['mouth_w'] * 1.12); d.arc((_p(x - 0.07), _p(L['mouth_y'] - 0.13), _p(x + 0.07), _p(L['mouth_y'] + 0.06)), 285 if s_ > 0 else 165, 15 if s_ > 0 else 255, fill=c, width=w)
    if L.get('bags'):
        for s_ in (-1, 1): x = 0.5 + s_ * ex; d.arc((_p(x - er * 0.95), _p(ey + er * 0.3), _p(x + er * 0.95), _p(ey + er * 1.5)), 20, 160, fill=(*dark, 200), width=int(_p(0.013)))
    if L.get('freckles'):
        import random; rn = random.Random(L['freckles'])
        for s_ in (-1, 1):
            for _ in range(7): x, y, r = 0.5 + s_ * (0.17 + rn.random() * 0.2), 0.585 + rn.random() * 0.085, 0.006 + rn.random() * 0.004; d.ellipse((_p(x - r), _p(y - r), _p(x + r), _p(y + r)), fill=(*(int(c * 0.66) for c in sk), 235))
    for x, y, r, c in L.get('spots', ()): d.ellipse((_p(x - r), _p(y - r), _p(x + r), _p(y + r)), fill=(*c, 255))
    if L.get('scar'): x, y = _p(.63), _p(.055); u = _p(.034); d.line([(x, y), (x - u * .7, y + u * 1.5), (x + u * .5, y + u * 1.5), (x - u * .4, y + u * 3.2)], fill=(196, 96, 78, 255), width=int(_p(.013)), joint='curve')
    if L.get('shadow'):                                       # eye shadow above the eyes
        for s_ in (-1, 1): x = 0.5 + s_ * ex; d.pieslice((_p(x - er * 1.22), _p(ey - er * 1.42), _p(x + er * 1.22), _p(ey + er * 1.1)), 185, 355, fill=(*L['shadow'], 255))


def _overlays(big, emo, L=None):
    ex = EXTRA.get(emo, {})
    d = ImageDraw.Draw(big)
    if ex.get('vein'):    # comic anger mark at the temple
        x, y, r, w = _p(0.84), _p(0.12), _p(0.05), int(_p(0.013))
        for a in (45, 135, 225, 315):
            c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
            d.arc((x + c * r * 0.9 - r * 0.6, y + s_ * r * 0.9 - r * 0.6, x + c * r * 0.9 + r * 0.6, y + s_ * r * 0.9 + r * 0.6),
                  a + 90, a + 270, fill=(200, 30, 30, 255), width=w)
    if ex.get('tear') and L:                                   # a tear hanging from the outer corner of each eye
        for s_ in (-1, 1): x, y, r = _p(0.5 + s_ * (0.5 - L['eye_x']) + s_ * L['eye_r'] * 0.55), _p(L['eye_y'] + L['eye_r'] * 1.35), _p(0.026); d.polygon([(x, y - r * 2.3), (x - r, y), (x + r, y)], fill=(140, 205, 250, 255)); d.ellipse((x - r, y - r, x + r, y + r), fill=(140, 205, 250, 255)); d.ellipse((x - r * 0.45, y - r * 0.5, x, y), fill=(245, 252, 255, 255))
    if ex.get('sweat'):   # sweat drop at the side of the forehead
        x, y, r = _p(0.13), _p(0.2), _p(0.032)
        d.polygon([(x, y - r * 2.4), (x - r, y), (x + r, y)], fill=(150, 205, 245, 255))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(150, 205, 245, 255))
        d.ellipse((x - r * 0.4, y - r * 0.6, x - r * 0.05, y - r * 0.1), fill=(240, 250, 255, 255))
        d.line([(x, y - r * 2.4), (x - r, y - r * 0.1)], fill=(*INK[:3], 160), width=int(_p(0.004)))


# ------------------------------------------------------------------ masks and helmets (stars): the lenses themselves act, there are no brows
LENS = {   # outline in eye radii, x outwards, y down: (top edge from the nose out, bottom edge from outside back), fill, rim
    'web': ([(-.92, .20), (-.70, -.34), (-.10, -.72), (.60, -.94), (1.22, -1.00)], [(1.16, -.25), (.86, .42), (.24, .80), (-.46, .70)], (247, 249, 255), (29, 26, 34)),
    'plate': ([(-1.0, -.30), (0, -.40), (1.0, -.52)], [(1.06, .20), (.2, .36), (-.86, .34)], (214, 250, 255), (92, 58, 14)),
    'cowl': ([(-1.02, .20), (-.2, -.22), (1.05, -.62)], [(1.0, -.05), (.62, .42), (-.30, .50)], (252, 252, 255), (12, 12, 18)),
    'gloom': ([(-1.0, -.30), (0, -.56), (1.0, -.66)], [(1.06, .30), (.66, .64), (-.72, .60)], (128, 14, 18), (6, 6, 9))}
COWL = (32, 33, 43)


def _lens(big, L, cx, cy, emo, blink, look, side, pupil):
    """One lens: tilts, squints, widens and bends its lower edge like the eye it stands for."""
    top, bot, fill, rim = LENS[L['helm']]; ang, lift, corner, esc, psc, xlid = EMO[emo]; X = EXTRA.get(emo, {}); xlid = X.get('lid', {}).get(side, xlid)
    if side in X.get('brow', {}): ang = X['brow'][side][0]
    r = _p(L['eye_r']) * (1 + (esc - 1) * (.42 if L['helm'] == 'web' else .8)); a = -math.radians(ang) * .42; lid = max(0.0, xlid); low = X.get('low', 0.0) * (.85 if L['helm'] == 'web' else 1.35); tall = 1.0 if xlid >= 0 else 1.16; tall *= 1 - .90 * blink
    ox, oy = look[0] * r * .10 * side, look[1] * r * .10; ca, sa = math.cos(a), math.sin(a)
    def P(x, y): y *= tall; x, y = x * ca - y * sa, x * sa + y * ca; return (cx + side * (x * r + ox), cy + y * r + oy)
    def sm(Q):                                                # Catmull-Rom through the outline
        out = []; Q = [Q[0]] + Q + [Q[-1]]
        for i in range(1, len(Q) - 2):
            for k in range(8): t = k / 8; out.append(tuple(.5 * (2 * Q[i][j] + (Q[i + 1][j] - Q[i - 1][j]) * t + (2 * Q[i - 1][j] - 5 * Q[i][j] + 4 * Q[i + 1][j] - Q[i + 2][j]) * t * t + (3 * Q[i][j] - Q[i - 1][j] - 3 * Q[i + 1][j] + Q[i + 2][j]) * t ** 3) for j in (0, 1)))
        return out + [Q[-1]]
    up, dn = sm(top), sm([top[-1]] + bot + [top[0]]); ys = [y for _, y in up + dn]; y0, y1 = min(ys), max(ys); h = y1 - y0; cut = y0 + h * min(.62, lid * 1.15); sl = -.55 * math.tan(math.radians(ang)) * (lid > 0)
    up = [(x, max(y, cut + sl * x * .5)) for x, y in up]; dn = [(x, min(max(y, cut + sl * x * .5), y1 - h * low - (h * .16 * (1 - x * x * .6) if low else 0))) for x, y in dn]; poly = [P(x, y) for x, y in up + dn]
    d = ImageDraw.Draw(big); w = int(r * (.26 if L['helm'] == 'web' else .15)); d.line(poly + [poly[0], poly[1]], fill=(*rim, 255), width=w, joint='curve'); [d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=(*rim, 255)) for x, y in poly]; d.polygon(poly, fill=(*fill, 255))
    if blink > .8: return
    m = Image.new('L', big.size, 0); ImageDraw.Draw(m).polygon(poly, fill=255); lay = Image.new('RGBA', big.size, (0, 0, 0, 0)); q = ImageDraw.Draw(lay); c = lambda x, y, s_, col: q.ellipse((x - s_, y - s_, x + s_, y + s_), fill=col)
    if L['helm'] == 'web': q.polygon([P(-1, .52), P(1.4, .10), P(1.4, 1.2), P(-1, 1.2)], fill=(206, 218, 240, 255))
    elif L['helm'] == 'cowl': c(cx + look[0] * r * .45, cy + r * (.05 + look[1] * .15), r * .17 * psc * pupil * 1.2, (16, 16, 24, 255))
    elif L['helm'] == 'gloom': x, y = cx + look[0] * r * .45, cy + r * (.02 + look[1] * .2); [c(x, y, r * k * (.7 + .3 * psc) * pupil, (*v, 255)) for k, v in ((.62, (190, 24, 26)), (.40, (255, 60, 50)), (.20, (255, 190, 170)))]; q.line([P(-.6, -.30), P(.1, -.42)], fill=(139, 144, 165, 255), width=int(r * .09))
    big.paste(lay, (0, 0), Image.composite(m, Image.new('L', big.size, 0), lay.split()[3]))


def _helm(big, L, emo, vis, blink, look, side_pupil=1.0):
    k = L['helm']; d = ImageDraw.Draw(big); pt = lambda *Q: [(_p(x), _p(y)) for x, y in Q]
    if k == 'cowl': _under(big, L); d = ImageDraw.Draw(big); d.polygon(pt((0, 0), (1, 0), (1, 1), (.90, 1), (.86, .62), (.62, .60), (.5, .66), (.38, .60), (.14, .62), (.10, 1), (0, 1)), fill=(*COWL, 255))
    if k == 'plate': ln = (110, 68, 14, 255); w = int(_p(.010)); [d.line(pt((.5 + s_ * .43, .56), (.5 + s_ * .30, .70), (.5 + s_ * .26, .99)), fill=ln, width=w, joint='curve') for s_ in (-1, 1)]; d.line(pt((.27, .66), (.42, .69), (.58, .69), (.73, .66)), fill=ln, width=w, joint='curve')
    if k == 'gloom': d.polygon(pt((.02, .16), (.5, .24), (.98, .16), (.98, .62), (.02, .62)), fill=(46, 49, 60, 255))
    for side in (-1, 1): _lens(big, L, _p(.5 + side * (.5 - L['eye_x'])), _p(L['eye_y']), emo, blink, look, side, side_pupil)
    if k == 'cowl': _mouth(big, L, emo, vis, None)
    elif k in ('web', 'plate'):                                # cloth that stretches over the mouth, or a lit slot
        d = ImageDraw.Draw(big); over = EXTRA.get(emo, {}).get('mouth') if vis in ('rest', 'M') else None; w0, h0, *_, rnd = MOUTH.get(over) or VIS['rest' if over else vis]; W = _p(L['mouth_w']) * w0; H = _p(L['mouth_w']) * h0 * (.8 if k == 'web' else .45); y = _p(L['mouth_y']); lf = _p(L['mouth_w']) * EMO[emo][2] * (.5 if k == 'web' else .22)
        env = [(-1 + i / 15, (1 - (-1 + i / 15) ** 2) ** (.5 if rnd else .8)) for i in range(31)]; T = [(_p(.5) + W * t, y - lf * t * t + lf * .35 - H * .35 * e) for t, e in env]; B = [(_p(.5) + W * t, y - lf * t * t + lf * .35 + H * .65 * e) for t, e in env]
        if H > _p(.012): d.polygon(T + B[::-1], fill=(110, 12, 22, 255) if k == 'web' else (190, 246, 255, 255)); d.line(T + B[::-1] + T[:1], fill=(29, 26, 34, 255) if k == 'web' else (92, 58, 14, 255), width=int(_p(.012)), joint='curve')
        else: d.line(T, fill=(60, 8, 16, 255) if k == 'web' else (92, 58, 14, 255), width=int(_p(.016)), joint='curve')


def draw(who, emo='neutral', vis='rest', blink=0.0, look=(0.0, 0.0), talk=0.0, pupil=1.0, jit=(0.0, 0.0)):
    """pupil: extra pupil scale (dilate > 1 > contract); jit: whole-face offset (fraction of S) for tremors."""
    L = LOOK[who]
    if 'look' in EXTRA.get(emo, {}):   # forced gaze keeps the side of the partner
        fx, fy = EXTRA[emo]['look']; look = (fx * (1 if look[0] >= 0 else -1), fy)
    big = Image.new('RGBA', (S * SS, S * SS), (0, 0, 0, 0))
    if L.get('helm'):                                         # masks and helmets
        _helm(big, L, emo, vis, blink, look, pupil); _overlays(big, emo, L)
        if jit != (0.0, 0.0): big = big.transform(big.size, Image.AFFINE, (1, 0, -_p(jit[0]), 0, 1, -_p(jit[1])), resample=Image.BILINEAR)
        return big.resize((S, S), Image.LANCZOS)
    if L['blush']:
        bl = Image.new('RGBA', big.size, (0, 0, 0, 0)); db = ImageDraw.Draw(bl)
        for sx in (0.19, 0.81):
            r = _p(0.075); x, y = _p(sx), _p(0.63)
            db.ellipse((x - r * 1.2, y - r * 0.75, x + r * 1.2, y + r * 0.75), fill=(236, 110, 110, int(255 * 0.4 * L['blush'])))
        big = Image.alpha_composite(big, bl.filter(ImageFilter.GaussianBlur(_p(0.02))))
    if EXTRA.get(emo, {}).get('flush'):   # red rage flush on the skin, under eyes and brows
        fl = Image.new('RGBA', big.size, (0, 0, 0, 0)); ImageDraw.Draw(fl).ellipse((_p(0.05), _p(0.0), _p(0.95), _p(0.6)), fill=(*L.get('flush', (220, 40, 30)), 110))
        big.alpha_composite(fl.filter(ImageFilter.GaussianBlur(_p(0.06))))
    _under(big, L); d = ImageDraw.Draw(big)
    for side in L.get('eyes', (-1, 1)):                       # (-1, 1), or (-1, 1, 0) for a three-eyed creature
        cx = _p(0.5 + side * (0.5 - L['eye_x'])); cy = _p(L['eye_y'] - (0.035 if side == 0 else 0))
        _eye(big, L, cx, cy, emo, blink, look, side, pupil)
        d = ImageDraw.Draw(big); _brow(d, L, cx, emo, side, talk)
    if L.get('nose') == 'none': pass                          # the head carries a modelled nose
    elif LOOK.get(who, {}).get('tough'):   # nose bridge shadow + chin cleft hint: a tougher face
        d.line([(_p(0.5), _p(0.56)), (_p(0.5), _p(0.62))], fill=(*INK[:3], 70), width=int(_p(0.01)))
    else:
        d.arc((_p(0.47), _p(0.55), _p(0.53), _p(0.62)), 200, 340, fill=(*INK[:3], 90), width=int(_p(0.008)))
    _mouth(big, L, emo, vis, who)
    _overlays(big, emo, L)
    if jit != (0.0, 0.0):
        big = big.transform(big.size, Image.AFFINE, (1, 0, -_p(jit[0]), 0, 1, -_p(jit[1])), resample=Image.BILINEAR)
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
