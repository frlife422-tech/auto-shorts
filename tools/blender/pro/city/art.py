"""Everything printed or on a screen inside the city: product labels, menus, posters, photos, notices, displays.
All our own artwork, drawn at double size and reduced. python3 -m city.art -> assets/generated/city/*.png"""
import math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
OUT = os.path.join(ROOT, 'assets', 'generated', 'city')
INTER = os.path.join(ROOT, 'assets', 'fonts', 'InterDisplay-Black.otf')
SS = 2


def rgb(h): return tuple(int(x) for x in h) if isinstance(h, tuple) else ((h >> 16) & 255, (h >> 8) & 255, h & 255)


def mixc(a, b, t): return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


class A:
    """A drawing surface in final pixels (kept at 2x)."""

    def __init__(s, w, h, bg=0xffffff):
        s.w, s.h = w, h; s.im = Image.new('RGB', (w * SS, h * SS), rgb(bg)); s.d = ImageDraw.Draw(s.im); s.o = (0, 0); s.k = 1.0

    def at(s, x=0, y=0, k=1.0): s.o = (x, y); s.k = k; return s

    def p(s, x, y): return ((s.o[0] + x * s.k) * SS, (s.o[1] + y * s.k) * SS)

    def poly(s, P, c): s.d.polygon([s.p(*q) for q in P], fill=rgb(c) if isinstance(c, int) else c)

    def rect(s, x0, y0, x1, y1, c, r=0, line=None, lw=2):
        a, b = s.p(x0, y0), s.p(x1, y1); c = rgb(c) if isinstance(c, int) else c; line = rgb(line) if isinstance(line, int) else line
        s.d.rounded_rectangle((*a, *b), r * s.k * SS, fill=c, outline=line, width=int(lw * s.k * SS) if line else 0)

    def oval(s, x, y, rx, ry=None, c=0, line=None, lw=2):
        ry = rx if ry is None else ry; a, b = s.p(x - rx, y - ry), s.p(x + rx, y + ry); s.d.ellipse((*a, *b), fill=rgb(c) if isinstance(c, int) else c, outline=rgb(line) if line is not None else None, width=int(lw * s.k * SS) if line is not None else 0)

    def line(s, P, c, w=2): s.d.line([s.p(*q) for q in P], fill=rgb(c) if isinstance(c, int) else c, width=max(1, int(w * s.k * SS)), joint='curve')

    def arc(s, x, y, rx, ry, a0, a1, c, w=2): a, b = s.p(x - rx, y - ry), s.p(x + rx, y + ry); s.d.arc((*a, *b), a0, a1, fill=rgb(c), width=max(1, int(w * s.k * SS)))

    def font(s, size): return ImageFont.truetype(INTER, max(4, int(size * s.k * SS)))

    def text(s, t, x, y, size, c=0, fit=None, al='c', out=None, ow=0):
        """fit = greatest width; the size shrinks to it."""
        f = s.font(size)
        if fit:
            L = s.d.textlength(t, font=f) / (SS * s.k)
            if L > fit: f = s.font(size * fit / L)
        X, Y = s.p(x, y); s.d.text((X, Y), t, font=f, fill=rgb(c), anchor={'c': 'mm', 'l': 'lm', 'r': 'rm'}[al], stroke_width=int(ow * s.k * SS) if out is not None else 0, stroke_fill=rgb(out) if out is not None else None)

    def grad(s, x0, y0, x1, y1, c0, c1):
        n = 48
        for i in range(n): a, b = s.p(x0, y0 + (y1 - y0) * i / n), s.p(x1, y0 + (y1 - y0) * (i + 1) / n + 0.6); s.d.rectangle((*a, *b), fill=mixc(rgb(c0), rgb(c1), i / (n - 1)))

    def rays(s, x, y, r, c, n=14, a0=0.0):
        for i in range(n): t = a0 + 2 * math.pi * i / n; u = t + math.pi / n; s.poly([(x, y), (x + r * math.cos(t), y + r * math.sin(t)), (x + r * math.cos(u), y + r * math.sin(u))], c)

    def star(s, x, y, r, c, n=5, q=0.45, a=-90): s.poly([(x + (r if i % 2 == 0 else r * q) * math.cos(math.radians(a + 180 * i / n)), y + (r if i % 2 == 0 else r * q) * math.sin(math.radians(a + 180 * i / n))) for i in range(2 * n)], c)

    def halft(s, x0, y0, x1, y1, c, step=10, r=2.4):
        y = y0; k = 0
        while y < y1:
            x = x0 + (step / 2 if k % 2 else 0)
            while x < x1: s.oval(x, y, r * (0.4 + 0.9 * (y - y0) / max(1, y1 - y0)), None, c); x += step
            y += step * 0.86; k += 1

    def save(s, name, wear=0.0, seed=1):
        im = s.im.resize((s.w, s.h), Image.LANCZOS)
        if wear:                                                                 # paper: faint stains, folds
            rnd = random.Random(seed); m = Image.new('L', (s.w, s.h), 255); d = ImageDraw.Draw(m)
            for _ in range(int(40 * wear)): x, y, r = rnd.randrange(s.w), rnd.randrange(s.h), rnd.randint(10, 90); d.ellipse((x - r, y - r, x + r, y + r), fill=rnd.randint(228, 250))
            m = m.filter(ImageFilter.GaussianBlur(14)); d = ImageDraw.Draw(m); d.line((0, s.h / 2, s.w, s.h / 2 + 3), fill=225, width=2); im = ImageChops.multiply(im, Image.merge('RGB', (m, m, m)))
        os.makedirs(OUT, exist_ok=True); im.save(os.path.join(OUT, name + '.png')); return im


# ------------------------------------------------------------------ small pictures used on many things
def pizza(a, x, y, r, slices=True, missing=0, seed=1):
    rnd = random.Random(seed); a.oval(x, y, r, None, 0xb8692a); a.oval(x, y, r * 0.95, None, 0xd98c3f); a.oval(x, y, r * 0.85, None, 0xc9331f); a.oval(x, y, r * 0.82, None, 0xf6c24a)
    for _ in range(26): t, q = rnd.uniform(0, 6.3), r * 0.74 * math.sqrt(rnd.random()); a.oval(x + q * math.cos(t), y + q * math.sin(t), r * rnd.uniform(0.04, 0.1), None, rnd.choice((0xffdc7a, 0xeeb23a, 0xffe9a8)))
    P = [(0.0, 0.0)] + [(0.33, k * 1.257 + 0.3) for k in range(5)] + [(0.63, k * 0.785) for k in range(8)]
    for q, t in P: px, py = x + r * q * math.cos(t), y + r * q * math.sin(t); a.oval(px, py, r * 0.125, None, 0x8e1c14); a.oval(px, py, r * 0.108, None, 0xcc3a28); a.oval(px - r * 0.03, py - r * 0.03, r * 0.035, None, 0xe8705a)
    for k in range(9): t, q = rnd.uniform(0, 6.3), r * rnd.uniform(0.2, 0.72); a.oval(x + q * math.cos(t), y + q * math.sin(t), r * 0.07, r * 0.035, 0x3d8b37)
    if slices: [a.line([(x - r * 0.93 * math.cos(k * math.pi / 4), y - r * 0.93 * math.sin(k * math.pi / 4)), (x + r * 0.93 * math.cos(k * math.pi / 4), y + r * 0.93 * math.sin(k * math.pi / 4))], 0xa9601f, r * 0.02) for k in range(4)]


def slice_(a, x, y, s):
    a.poly([(x - s * 0.62, y - s * 0.6), (x + s * 0.62, y - s * 0.6), (x, y + s)], 0xc9331f); a.poly([(x - s * 0.55, y - s * 0.56), (x + s * 0.55, y - s * 0.56), (x, y + s * 0.9)], 0xf6c24a); a.rect(x - s * 0.72, y - s * 0.82, x + s * 0.72, y - s * 0.5, 0xd98c3f, s * 0.16)
    for px, py in ((-0.22, -0.28), (0.24, -0.2), (0.0, 0.18), (-0.02, 0.55)): a.oval(x + s * px, y + s * py, s * 0.14, None, 0xb52a1e); a.oval(x + s * px - 0.03 * s, y + s * py - 0.03 * s, s * 0.06, None, 0xe0604c)
    a.poly([(x + s * 0.12, y + s * 0.5), (x + s * 0.2, y + s * 0.4), (x + s * 0.2, y + s * 0.95), (x + s * 0.14, y + s * 0.95)], 0xffdf80)


def barbell(a, x, y, s, c=0xf4f4f4, rot=0.0):
    ca, sa = math.cos(rot), math.sin(rot); T = lambda px, py: (x + s * (px * ca - py * sa), y + s * (px * sa + py * ca)); R = lambda x0, y0, x1, y1, col: a.poly([T(x0, y0), T(x1, y0), T(x1, y1), T(x0, y1)], col)
    R(-1.0, -0.03, 1.0, 0.03, 0xc9ced4)
    for k in (-1, 1):
        for i, (o, h, col) in enumerate(((0.62, 0.42, c), (0.74, 0.42, c), (0.85, 0.3, 0xffc21a))): q = sorted((k * o, k * (o + 0.1))); R(q[0], -h, q[1], h, col)


def head(a, x, y, s, skin=0xf2c6a0, hair=0x2b1a10, hat=None, mus=False, glasses=False, mood='smile', brow=0.0, band=None):
    """Blocky portrait: cube head in slight three-quarter light. s = half width."""
    d = mixc(rgb(skin), (70, 30, 10), 0.2); a.rect(x - s * 0.45, y + s * 0.8, x + s * 0.45, y + s * 1.5, d, s * 0.1); a.rect(x - s, y - s, x + s, y + s, skin, s * 0.2); a.poly([(x + s * 0.72, y - s * 0.95), (x + s, y - s * 0.8), (x + s, y + s * 0.8), (x + s * 0.72, y + s * 0.95)], d)
    if hair is not None: a.rect(x - s * 1.06, y - s * 1.22, x + s * 1.06, y - s * 0.55, hair, s * 0.2); a.rect(x - s * 1.06, y - s * 0.8, x - s * 0.8, y + s * 0.1, hair, s * 0.08)
    for k in (-1, 1): a.oval(x + k * s * 0.38, y - s * 0.02, s * 0.19, s * 0.23, 0xffffff); a.oval(x + k * s * 0.36, y, s * 0.1, s * 0.13, 0x1a1a1a); a.oval(x + k * s * 0.39, y - s * 0.05, s * 0.035, None, 0xffffff); a.line([(x + k * s * 0.6, y - s * (0.36 - brow)), (x + k * s * 0.18, y - s * (0.36 + brow))], hair if hair is not None else 0x4a3020, s * 0.09)
    if glasses: [a.rect(x + k * s * 0.38 - s * 0.27, y - s * 0.29, x + k * s * 0.38 + s * 0.27, y + s * 0.25, None, s * 0.1, 0x222222, s * 0.06) for k in (-1, 1)]; a.line([(x - s * 0.12, y - s * 0.05), (x + s * 0.12, y - s * 0.05)], 0x222222, s * 0.06)
    if mood == 'smile': a.d.chord((*a.p(x - s * 0.4, y + s * 0.15), *a.p(x + s * 0.4, y + s * 0.72)), 0, 180, fill=(120, 25, 25)); a.rect(x - s * 0.32, y + s * 0.43, x + s * 0.32, y + s * 0.52, 0xffffff, s * 0.03)
    elif mood == 'flat': a.line([(x - s * 0.28, y + s * 0.5), (x + s * 0.28, y + s * 0.5)], 0x5a2418, s * 0.07)
    elif mood == 'sad': a.arc(x, y + s * 0.7, s * 0.3, s * 0.22, 190, 350, 0x5a2418, s * 0.07)
    if mus: a.d.chord((*a.p(x - s * 0.5, y + s * 0.18), *a.p(x + s * 0.02, y + s * 0.62)), 180, 20, fill=rgb(hair or 0x2b1a10)); a.d.chord((*a.p(x - s * 0.02, y + s * 0.18), *a.p(x + s * 0.5, y + s * 0.62)), 160, 360, fill=rgb(hair or 0x2b1a10))
    if band: a.rect(x - s * 1.08, y - s * 0.78, x + s * 1.08, y - s * 0.42, band, s * 0.08); a.rect(x - s * 1.08, y - s * 0.65, x + s * 1.08, y - s * 0.55, 0xffffff)
    if hat == 'chef': a.rect(x - s * 0.95, y - s * 1.5, x + s * 0.95, y - s * 0.75, 0xffffff, s * 0.08); [a.oval(x + k * s * 0.6, y - s * 1.75, s * 0.55, None, 0xffffff) for k in (-1, 0, 1)]
    if hat == 'cop': a.rect(x - s * 1.1, y - s * 1.35, x + s * 1.1, y - s * 0.75, 0x1c3f7a, s * 0.15); a.rect(x - s * 0.95, y - s * 0.82, x + s * 0.95, y - s * 0.66, 0x101a2c, s * 0.05); a.star(x, y - s * 1.05, s * 0.18, 0xffd23f)


def bust(a, x, y, s, shirt, **k):
    a.rect(x - s * 1.7, y + s * 1.25, x + s * 1.7, y + s * 4, shirt, s * 0.35); head(a, x, y, s, **k)


BRUTUS = dict(skin=0xdfa06a, hair=0xe8b83a, band=0xe03a2f); BIX = dict(skin=0xd9a27c, hair=0x3b2417); TONY = dict(skin=0xe9b78f, hair=0x2b1a10, hat='chef', mus=True); VO = dict(skin=0xf0cdb0, hair=0xe8e8ee, glasses=True); SIND = dict(skin=0xe2b08a, hair=0x8a8a90, mus=True, mood='flat', brow=0.1)


# ------------------------------------------------------------------ product labels: 8 families x 8 designs
CW, CH = 256, 384
FAM = ['cereal', 'chips', 'can', 'pasta', 'sweets', 'drink', 'clean', 'care']


def bowl(a, x, y, s, c, bits): a.oval(x, y, s, s * 0.34, 0xfdfdfd); [a.oval(x + s * 0.8 * math.cos(i * 2.4) * (i / 26) ** 0.5, y - 2 + s * 0.24 * math.sin(i * 2.4) * (i / 26) ** 0.5, s * 0.11, s * 0.09, bits[i % len(bits)]) for i in range(26)]; a.d.chord((*a.p(x - s, y - s * 0.75), *a.p(x + s, y + s * 0.8)), 0, 180, fill=rgb(c)); a.d.arc((*a.p(x - s, y - s * 0.34), *a.p(x + s, y + s * 0.34)), 0, 180, fill=(255, 255, 255), width=int(5 * a.k * SS))


def product(a, f, k):
    """One label in a CW x CH cell."""
    rnd = random.Random(f * 31 + k)
    if f == 0:                                                                   # cereal boxes
        n, sub, c0, c1, bits = (('CRUNCH-O', 'HONEY RINGS', 0xffc21a, 0xff8c1a, (0xe8a33a, 0xd08a22)), ('BLOK FLAKES', 'CORN, BUT SQUARE', 0xe63946, 0xa81d33, (0xf6c24a, 0xe8a33a)), ('CHOCO BRICKS', 'BUILD BREAKFAST', 0x6a3d20, 0x3d2010, (0x5a3018, 0x7a4524)), ('MOON LOOPS', '9 COLORS OF SUGAR', 0x3a56d4, 0x1f2f8f, (0xff70a6, 0x70d6ff, 0xffd670, 0xb8f04a)), ('OAT DUDE', 'PLAIN. PROUDLY.', 0xe9dcc0, 0xc9b183, (0xd9b878, 0xc9a35c)), ('BERRY BAM', 'EXPLODES IN MILK', 0xc23a94, 0x7a1f6a, (0xe63976, 0x6a2fb0)), ('SIR WHEAT', 'WITH A MUSTACHE', 0x2a9d6f, 0x146b48, (0xe0b060, 0xc98a3a)), ('GAINZ', '40G PROTEIN', 0x1c1d22, 0x4a0f12, (0xc98a4b, 0x8a5a2a)))[k]
        a.grad(0, 0, CW, CH, c0, c1); a.rays(CW / 2, 250, 260, mixc(rgb(c0), (255, 255, 255), 0.18), 12, 0.1); a.rect(0, 0, CW, 14, c1); bowl(a, CW / 2, 268, 92, 0xffffff if k != 4 else 0x2a7ab8, bits); a.text(n, CW / 2, 70, 58, 0xffffff if k != 4 else 0x5a3a18, CW - 24, out=0x1a1a1a if k != 4 else 0xffffff, ow=5); a.rect(20, 112, CW - 20, 142, 0x1a1a1a, 6); a.text(sub, CW / 2, 127, 20, 0xffe28a, CW - 56); a.oval(214, 186, 32, None, 0xffffff); a.text(('NEW!', 'BIG!', 'WOW', 'FREE TOY', 'MEH', 'BAM!', 'SIR', 'BEAST')[k], 214, 186, 18, 0xd22c2c, 54); a.rect(0, CH - 34, CW, CH, 0x1a1a1a); a.text('NET WT 14 OZ (397 g)', 12, CH - 17, 14, 0xffffff, al='l')
    elif f == 1:                                                                 # crisp bags
        n, fl, c0, c1 = (('KRAK', 'SALT & VINEGAR', 0x1fa3d8, 0x0b5f94), ('KRAK', 'EXTRA CHEESE', 0xff9f1c, 0xd9480f), ('KRAK', 'HOT HOT HOT', 0xe01e37, 0x6e0d18), ('KRAK', 'SOUR CREAM', 0x3fae5a, 0x17693a), ('TORTI', 'NACHO CORNER', 0xffc21a, 0xb0301c), ('TORTI', 'COOL LIME', 0x9bd12f, 0x3b7a1e), ('POPZ', 'BUTTER CORN', 0xfff0c2, 0xf2b52a), ('PUFFO', 'CHEESE CLOUDS', 0x7a3fd0, 0x3c1a7a))[k]
        a.grad(0, 0, CW, CH, c0, c1); a.halft(0, 200, CW, CH - 40, mixc(rgb(c1), (0, 0, 0), 0.15), 13, 3); a.rect(0, 0, CW, 20, mixc(rgb(c1), (255, 255, 255), 0.35)); a.rect(0, CH - 20, CW, CH, mixc(rgb(c1), (255, 255, 255), 0.35)); [a.line([(i * 8, 0), (i * 8, 18)], c1, 1) for i in range(32)]; a.poly([(0, 60), (CW, 34), (CW, 132), (0, 158)], 0xffffff); a.text(n, CW / 2, 96, 86, c1, CW - 26); a.text(fl, CW / 2, 180, 26, 0xffffff if k != 6 else 0x7a3a10, CW - 30, out=c1 if k != 6 else 0xffffff, ow=3)
        for i in range(7):
            x, y = 50 + (i % 4) * 52 + rnd.uniform(-8, 8), 250 + (i // 4) * 56 + rnd.uniform(-8, 8)
            if k in (4, 5): a.poly([(x - 30, y + 20), (x + 30, y + 14), (x - 2, y - 30)], 0xc97a1c); a.poly([(x - 26, y + 17), (x + 26, y + 12), (x - 2, y - 25)], 0xf2b440)
            elif k == 6: [a.oval(x + q * 12, y + r_ * 10, 14, None, 0xfffbe6) for q, r_ in ((-1, 0), (1, 0), (0, -1), (0, 1))]; a.oval(x, y, 8, None, 0xf6d060)
            elif k == 7: a.arc(x, y, 24, 20, 20, 250, 0xff8c1a, 15)
            else: a.oval(x, y, 32, 23, 0xc98a2a); a.oval(x, y - 1, 29, 20, 0xf6cf68); a.arc(x, y - 1, 20, 12, 200, 330, 0xe0ac3e, 2)
    elif f == 2:                                                                 # cans
        n, c0, c1, pic = (('TOMATO SOUP', 0xd62828, 0xffffff, 't'), ('SWEET CORN', 0xf6b91a, 0x1f7a3a, 'c'), ('BEANS. JUST BEANS', 0x2a5fa8, 0xffe28a, 'b'), ('PEAS PLEASE', 0x3f9b46, 0xffffff, 'p'), ('CHICKEN-ISH SOUP', 0xf4ead2, 0xc0392b, 'k'), ('TUNA MAYBE', 0x1c7f8c, 0xffffff, 'f'), ('PINEAPPLE RINGS', 0xffd23f, 0x7a4a10, 'r'), ('MEATBALLS (6)', 0x7a2a1c, 0xffe28a, 'm'))[k]
        a.rect(0, 0, CW, CH, c0); a.rect(0, 26, CW, 40, c1); a.rect(0, CH - 40, CW, CH - 26, c1); a.rect(0, 120, CW, 196, mixc(rgb(c0), (0, 0, 0), 0.25)); w = n.split(); mid = (len(w) + 1) // 2; a.text(' '.join(w[:mid]), CW / 2, 80, 42, c1, CW - 24); a.text(' '.join(w[mid:]), CW / 2, 158, 48, 0xffffff, CW - 24); cx, cy = CW / 2, 272; a.oval(cx, cy, 78, 62, 0xffffff)
        if pic == 't': a.oval(cx, cy + 4, 44, 38, 0xe03a2a); a.star(cx, cy - 30, 20, 0x3f9b46, 6); a.oval(cx - 16, cy - 8, 9, 6, 0xff8a78)
        elif pic == 'c': [a.oval(cx - 40 + i * 9, cy - 14 + j * 11 + (i % 2) * 3, 5.5, None, 0xffc21a if (i + j) % 3 else 0xf0a810) for i in range(10) for j in range(4)]; a.poly([(cx - 56, cy + 8), (cx, cy + 46), (cx - 20, cy + 6)], 0x3f9b46); a.poly([(cx + 56, cy + 8), (cx, cy + 46), (cx + 20, cy + 6)], 0x59b85c)
        elif pic in 'bpm':
            col = {'b': 0xb0522d, 'p': 0x59b85c, 'm': 0x6e3a20}[pic]; [(a.oval(cx + x, cy + y, 17 if pic != 'm' else 21, 12 if pic == 'b' else 17 if pic == 'p' else 20, mixc(rgb(col), (0, 0, 0), 0.25)), a.oval(cx + x - 2, cy + y - 2, 14 if pic != 'm' else 18, 9 if pic == 'b' else 14 if pic == 'p' else 17, col), a.oval(cx + x - 6, cy + y - 6, 4, 3, 0xffffff)) for x, y in ((-40, 6), (0, 14), (40, 6), (-20, -18), (20, -18), (0, 38) if pic != 'm' else (0, 34))]
        elif pic == 'k': a.oval(cx, cy, 34, 28, 0xe8a04a); a.poly([(cx + 24, cy - 14), (cx + 58, cy - 34), (cx + 50, cy - 16)], 0xf6ead2); a.oval(cx - 10, cy - 8, 8, 5, 0xffd08a); a.text('?', cx, cy + 2, 40, 0xffffff)
        elif pic == 'f': a.oval(cx - 6, cy, 46, 24, 0x5aa9c8); a.poly([(cx + 32, cy), (cx + 62, cy - 24), (cx + 62, cy + 24)], 0x5aa9c8); a.oval(cx - 32, cy - 6, 6, None, 0xffffff); a.oval(cx - 32, cy - 6, 3, None, 0); a.arc(cx - 14, cy, 12, 18, 280, 80, 0x2a7a98, 3)
        elif pic == 'r': [(a.oval(cx + x, cy + y, 30, 25, 0xe0a010), a.oval(cx + x, cy + y - 2, 28, 23, 0xffe066), a.oval(cx + x, cy + y, 11, 9, 0xffffff)) for x, y in ((-26, 4), (26, 4), (0, -16))]
        a.text('15 OZ', CW / 2, CH - 13, 15, c1 if k != 4 else 0x7a2a1c)
    elif f == 3:                                                                 # pasta, rice, flour, bread
        n, sub, c0 = (('PENNE', 'NONNA APPROVED', 0x1f4fa0), ('SPAGHETTI', '1.2 KM PER BOX', 0x1b8a4b), ('FUSILLI', 'TWIST AND SHOUT', 0xd62828), ('RICE RICE', 'YOU KNOW IT', 0xf4f1e6), ('FLOUR', 'DO NOT SNEEZE', 0xf3e4c4), ('SUGAR', 'OBVIOUSLY', 0xf7c8d8), ('MAC & CHZ', '3 MIN, NO SKILL', 0xffa51f), ('RAMEN', 'RENT IS DUE', 0xe4362c))[k]
        dk = 0x2a2a2a if k in (3, 4, 5) else 0xffffff; a.rect(0, 0, CW, CH, c0); a.rect(14, 14, CW - 14, CH - 14, None, 10, dk, 3); a.text(n, CW / 2, 68, 60, dk, CW - 44); a.text(sub, CW / 2, 110, 20, dk, CW - 50); a.rect(34, 142, CW - 34, 330, 0xfffaf0, 26); cx, cy = CW / 2, 236
        if k == 0: [a.poly([(cx + x - 20, cy + y + 10), (cx + x + 14, cy + y - 16), (cx + x + 24, cy + y - 6), (cx + x - 10, cy + y + 20)], (0xf2c14e, 0xe0a934)[i % 2]) for i, (x, y) in enumerate(((-50, -50), (0, -60), (44, -40), (-36, 0), (14, -8), (50, 14), (-46, 50), (2, 46), (46, 60)))]
        elif k == 1: [a.line([(cx - 52 + i * 7, cy - 82), (cx - 26 + i * 3.5, cy), (cx - 52 + i * 7, cy + 82)], (0xf2c14e, 0xe0a934)[i % 2], 4) for i in range(16)]; a.rect(cx - 32, cy - 9, cx + 32, cy + 9, 0xd62828, 4)
        elif k == 2: [a.line([(cx + x + 9 * math.sin(t * 1.4), cy + y - 26 + t * 5) for t in range(11)], (0xf2c14e, 0xe0a934)[i % 2], 10) for i, (x, y) in enumerate(((-52, -40), (-14, -46), (26, -40), (58, -36), (-46, 36), (-4, 34), (40, 40)))]
        elif k == 3: [a.oval(cx + rnd.uniform(-60, 60), cy + rnd.uniform(-70, 70), 7, 3.4, rnd.choice((0xe8e0cc, 0xd8ccb0, 0xc9bb98))) for _ in range(110)]
        elif k == 4: [a.line([(cx + s * (6 + 9 * i) * 0.6, cy + 60 - i * 22), (cx + s * 28, cy + 34 - i * 22)], 0xd9a441, 9) for i in range(6) for s in (-1, 1)]; a.line([(cx, cy + 84), (cx, cy - 74)], 0xb98a2f, 5)
        elif k == 5: [(a.poly([(cx + x - 22, cy + y), (cx + x, cy + y - 11), (cx + x + 22, cy + y), (cx + x, cy + y + 11)], 0xffffff), a.poly([(cx + x - 22, cy + y), (cx + x, cy + y + 11), (cx + x, cy + y + 36), (cx + x - 22, cy + y + 25)], 0xe4dbe4), a.poly([(cx + x + 22, cy + y), (cx + x, cy + y + 11), (cx + x, cy + y + 36), (cx + x + 22, cy + y + 25)], 0xcfc4d2)) for x, y in ((0, -60), (-26, -14), (26, -14), (-46, 34), (0, 34), (46, 34))]
        elif k == 6: bowl(a, cx, cy + 10, 66, 0x2a7ab8, (0xffb21f, 0xffd05a, 0xff9a0f))
        else: bowl(a, cx, cy + 14, 66, 0x1a1a1a, (0xf6d58a, 0xe8b860)); [a.line([(cx + 10 + i * 12, cy - 86), (cx - 10 + i * 8, cy + 4)], 0x8a4a20, 5) for i in range(2)]; [a.arc(cx - 30 + i * 26, cy - 36, 8, 16, 90, 270, 0xbbbbbb, 4) for i in range(3)]
    elif f == 4:                                                                 # biscuits and sweets
        n, sub, c0, c1 = (('CHONK', 'CHOC-CHIP COOKIES', 0x1f4fa0, 0xffffff), ('NOPE BAR', 'DO NOT SHARE', 0x4a2413, 0xffc21a), ('GUMMY BLOKS', '17% CHEWIER', 0xff4f9a, 0xffffff), ('MINTY', 'FOR AFTER PIZZA', 0x12a08a, 0xffffff), ('WAFR', 'LAYERS OF LIES', 0xe63946, 0xffe28a), ('DOTS', 'COUNT THEM', 0xffd23f, 0x222222), ('GRANNY\'S', 'BUTTER SHORTIES', 0x8a5fb0, 0xffe8f2), ('FUDGE', 'EMERGENCY SIZE', 0x2a1420, 0xff9ac4))[k]
        a.rect(0, 0, CW, CH, c0); a.poly([(0, CH), (CW, CH), (CW, 190), (0, 250)], mixc(rgb(c0), (0, 0, 0), 0.28)); a.text(n, CW / 2, 86, 66, c1, CW - 22); a.text(sub, CW / 2, 136, 21, c1, CW - 30); cx, cy = CW / 2, 262
        if k in (0, 6): [(a.oval(cx + x, cy + y, 46, None, 0xa86a2c), a.oval(cx + x - 2, cy + y - 3, 43, None, 0xe0a458), [a.oval(cx + x + 26 * math.cos(i * 1.3), cy + y + 24 * math.sin(i * 1.3), 7, None, 0x4a2413 if k == 0 else 0xf6d08a) for i in range(5)]) for x, y in ((-44, 24), (44, 26), (0, -26))]
        elif k in (1, 7): [a.rect(cx - 84 + i * 42, cy - 50 + j * 42, cx - 46 + i * 42, cy - 12 + j * 42, (0x6b3a1e, 0x7d4726)[(i + j) % 2], 5, 0x3a1c0c, 3) for i in range(4) for j in range(3)]
        elif k == 2: [(a.rect(cx + x - 20, cy + y - 20, cx + x + 20, cy + y + 20, c, 9), a.rect(cx + x - 13, cy + y - 14, cx + x - 5, cy + y - 6, 0xffffff, 3)) for x, y, c in ((-60, -20, 0xffd23f), (-10, -34, 0x4ad66d), (44, -16, 0x3fb8ff), (-36, 34, 0xff9f1c), (18, 28, 0xc77dff), (66, 40, 0xffd23f))]
        elif k == 3: [(a.oval(cx + x, cy + y, 34, None, 0xffffff), a.oval(cx + x, cy + y, 12, None, 0x0d7a68)) for x, y in ((-46, 10), (14, -20), (58, 34), (-8, 50))]
        elif k == 4: [a.rect(cx - 76, cy - 44 + i * 18, cx + 76, cy - 28 + i * 18, (0xe8b468, 0x6b3a1e)[i % 2], 3) for i in range(6)]
        else: [a.oval(cx + rnd.uniform(-90, 90), cy + rnd.uniform(-50, 80), 15, None, rnd.choice((0xe63946, 0x2ec4b6, 0x3a86c8, 0xff7f51, 0x8ac926, 0xffffff))) for _ in range(26)]
    elif f == 5:                                                                 # drinks
        n, sub, c0, c1 = (('FIZZ', 'COLA', 0xc0141c, 0xffffff), ('FIZZ', 'ORANGE', 0xff8a00, 0xffffff), ('FIZZ', 'LEMON-LIME', 0x2faa3f, 0xfff36a), ('ZAP!', 'ENERGY', 0x15161c, 0xb8ff2a), ('MOO', 'WHOLE MILK', 0xf6f8fc, 0x1f6fd0), ('H2-OH', 'JUST WATER', 0x9fdcff, 0x0f5fa8), ('GRAPE X', 'NO GRAPES HARMED', 0x6a2fb0, 0xffffff), ('ICED T', 'PEACH', 0xf4a259, 0x6a2a10))[k]
        a.rect(0, 0, CW, CH, c0); a.poly([(0, 230), (CW, 170), (CW, CH), (0, CH)], mixc(rgb(c0), (0, 0, 0) if k != 4 else (31, 111, 208), 0.25 if k != 4 else 1.0)); a.text(n, CW / 2, 110, 92, c1, CW - 20); a.text(sub, CW / 2, 172, 28, c1, CW - 30)
        cx, cy = CW / 2, 290
        if k == 3: a.poly([(cx + 14, cy - 70), (cx - 34, cy + 12), (cx - 4, cy + 12), (cx - 18, cy + 74), (cx + 38, cy - 16), (cx + 6, cy - 16)], 0xb8ff2a)
        elif k == 4: a.oval(cx, cy, 44, 36, 0xffffff); [a.oval(cx + s * 26, cy - 34, 12, 9, 0xffffff) for s in (-1, 1)]; a.oval(cx, cy + 14, 28, 17, 0xffb3c6); [a.oval(cx + s * 16, cy - 10, 5, None, 0x111111) for s in (-1, 1)]; [a.oval(cx + s * 10, cy + 14, 4, None, 0xb85a78) for s in (-1, 1)]; a.oval(cx - 26, cy - 14, 13, 16, 0x222222)
        elif k == 5: a.poly([(cx - 70, cy + 60), (cx - 14, cy - 40), (cx + 10, cy), (cx + 30, cy - 24), (cx + 76, cy + 60)], 0xffffff); a.poly([(cx - 34, cy - 4), (cx - 14, cy - 40), (cx + 2, cy - 12), (cx - 14, cy - 2)], 0x6fb8e8)
        else: [a.oval(cx + rnd.uniform(-90, 90), cy + rnd.uniform(-60, 80), rnd.uniform(3, 12), None, mixc(rgb(c0), (255, 255, 255), rnd.uniform(0.25, 0.6))) for _ in range(30)]; col = {0: 0x4a0a0a, 1: 0xffc04a, 2: 0xd8f04a, 6: 0x8a4fd8, 7: 0xff8a5a}[k]; a.oval(cx, cy, 40, None, col); a.oval(cx - 12, cy - 13, 11, 8, 0xffffff)
    elif f == 6:                                                                 # cleaning
        n, sub, c0, c1 = (('BLAST', 'KITCHEN', 0xff6a00, 0x1f4fd0), ('GLOW', 'WINDOWS', 0x2aa9f2, 0xffffff), ('SUDZ', 'LAUNDRY', 0x7a3fd0, 0xffe600), ('POOF', 'ODOR GONE', 0x18b39a, 0xffffff), ('SCRUB KING', 'DISHES', 0x3fae3a, 0xffffff), ('BLEACHY', 'CAREFUL!', 0xffffff, 0x1f6fd0), ('SOFT-E', 'FABRIC HUGS', 0xffa6c9, 0xffffff), ('TOILET HERO', 'BRAVE STUFF', 0x1f4fa0, 0xffffff))[k]
        a.rect(0, 0, CW, CH, c0); a.rays(CW / 2, 236, 230, mixc(rgb(c0), (255, 255, 255) if k != 5 else (31, 111, 208), 0.2), 10); a.rect(0, 40, CW, 130, c1 if k in (0, 5) else mixc(rgb(c0), (0, 0, 0), 0.3)); a.text(n, CW / 2, 86, 62, 0xffffff if k != 5 else 0xffffff, CW - 22); a.text(sub, CW / 2, 156, 27, 0xffffff if k != 5 else 0x1f6fd0, CW - 40)
        [(a.oval(x, y, r, None, mixc(rgb(c0), (255, 255, 255), 0.55)), a.oval(x - r * 0.3, y - r * 0.35, r * 0.25, None, 0xffffff)) for x, y, r in ((70, 270, 36), (150, 240, 26), (186, 300, 40), (112, 326, 24), (214, 226, 14), (44, 214, 14))]; a.star(CW / 2, 262, 40, 0xffffff, 4, 0.3)
    else:                                                                        # pets, paper, pharmacy
        n, sub, c0, c1 = (('WOOF', 'BEEF-ISH DINNER', 0xd8572a, 0xffffff), ('MEOWZA', 'TUNA PARTY', 0x6a4c93, 0xffffff), ('ROLLZ', '12 = 48 ROLLS?!', 0x8fd3f4, 0x1f4fa0), ('TISSU', 'SAD MOVIE PACK', 0xf6b8c8, 0x8a2a4a), ('FLEX JUICE', 'VANILLA GAINS', 0x202228, 0xffc21a), ('BANDAID-ISH', 'ASSORTED OOPS', 0xffffff, 0xd22c2c), ('SHAMPOOF', 'BIG HAIR', 0x2ec4b6, 0xffffff), ('GRRR', 'TOOTHPASTE', 0xe8f4ff, 0x1fa3d8))[k]
        a.rect(0, 0, CW, CH, c0); a.rect(0, 30, CW, 36, c1); a.rect(0, CH - 36, CW, CH - 30, c1); a.text(n, CW / 2, 92, 64, c1, CW - 20); a.text(sub, CW / 2, 140, 22, c1, CW - 30); cx, cy = CW / 2, 254; a.oval(cx, cy, 84, None, mixc(rgb(c0), (255, 255, 255), 0.35))
        if k in (0, 1): a.oval(cx, cy + 18, 34, 28, c1); [a.oval(cx + x, cy + y, 14, 18, c1) for x, y in ((-42, -10), (-16, -36), (16, -36), (42, -10))]
        elif k in (2, 3): a.oval(cx, cy - 34, 46, 20, 0xffffff); a.rect(cx - 46, cy - 34, cx + 46, cy + 46, 0xffffff); a.oval(cx, cy + 46, 46, 20, 0xeaeaf0); a.oval(cx, cy - 34, 46, 20, 0xf4f4f8, 0xd0d0da, 2); a.oval(cx, cy - 34, 16, 7, 0xc9a37a)
        elif k == 4: barbell(a, cx, cy, 76, 0xffc21a, -0.35)
        elif k == 5: a.rect(cx - 62, cy - 20, cx + 62, cy + 20, 0xe8b48a, 20); a.rect(cx - 22, cy - 20, cx + 22, cy + 20, 0xf6d8bc)
        elif k == 6: [a.oval(cx + 40 * math.cos(t), cy + 30 * math.sin(t), 26, None, 0xffffff) for t in (0, 1, 2, 3, 4, 5)]; a.oval(cx, cy, 34, None, 0xffffff)
        else: a.rect(cx - 52, cy - 26, cx + 52, cy + 26, 0xffffff, 12, 0x1fa3d8, 5); [a.line([(cx - 26 + i * 26, cy - 24), (cx - 26 + i * 26, cy + 24)], 0x1fa3d8, 4) for i in range(3)]


def atlas():
    a = A(CW * 8, CH * 8)
    for f in range(8):
        for k in range(8):
            c = A(CW, CH); product(c, f, k); a.im.paste(c.im, (k * CW * SS, f * CH * SS))
    a.save('products')


# ------------------------------------------------------------------ boards, posters, photos, notices, screens
def board(name, w, h, bg, draw, wear=0.0, seed=1): a = A(w, h, bg); draw(a); a.save(name, wear, seed)


def prices(a, x, y, w, rows, size, c, pc, step, dots=True):
    for i, (t, p) in enumerate(rows):
        yy = y + i * step; a.text(t, x, yy, size, c, al='l'); a.text(p, x + w, yy, size, pc, al='r')
        if dots:
            f = a.font(size); L = a.d.textlength(t, font=f) / SS / a.k + 10; R = w - a.d.textlength(p, font=f) / SS / a.k - 10
            while L < R: a.oval(x + L, yy + size * 0.28, 1.4, None, c); L += 9


def tonys():
    def m1(a):
        a.rect(0, 0, 900, 90, 0xb3201f); a.text('PIZZA', 40, 48, 62, 0xffe9b8, al='l'); a.text('WHOLE', 860, 48, 34, 0xffe9b8, al='r'); pizza(a, 700, 380, 215); prices(a, 40, 150, 400, (('MARGHERITA', '12'), ('PEPPERONI', '14'), ('FOUR CHEESE', '15'), ('THE BRUTUS', '39'), ('VEGGIE (WHY)', '13'), ('HAWAIIAN', 'NO')), 36, 0x2a1a12, 0xb3201f, 66); a.rect(40, 542, 460, 584, 0x1f6b3f, 8); a.text('THE BRUTUS SERVES 6. OR 1.', 250, 563, 22, 0xffffff, 400)
    def m2(a):
        a.rect(0, 0, 900, 90, 0x1f6b3f); a.text('BY THE SLICE', 40, 48, 58, 0xffffff, al='l'); slice_(a, 690, 300, 170); slice_(a, 810, 440, 90); prices(a, 40, 150, 440, (('SLICE', '3'), ('2 + SODA', '7'), ('GARLIC KNOTS', '5'), ('CALZONE', '11'), ('CANNOLI', '4'), ('STARING', '1/MIN')), 36, 0x2a1a12, 0x1f6b3f, 66); a.rect(40, 542, 520, 584, 0xb3201f, 8); a.text('NO REFUNDS. EVER. ASK BIX.', 280, 563, 22, 0xffffff, 460)
    def m3(a):
        a.rect(0, 0, 900, 90, 0xe0962a); a.text('DRINKS & MORE', 40, 48, 58, 0x2a1a12, al='l'); prices(a, 40, 150, 440, (('FOUNTAIN SODA', '2'), ('LEMONADE', '3'), ('ESPRESSO', '2'), ('TAP WATER', 'FREE*'), ('EXTRA CHEESE', '2'), ('EXTRA NAPKIN', '1')), 36, 0x2a1a12, 0xb3201f, 66); a.text('*CUP NOT INCLUDED', 40, 563, 22, 0x7a6a58, al='l')
        for i, (c, k) in enumerate(((0x5a1a10, 0xd22c2c), (0xffd23f, 0x2faa3f), (0xff8a00, 0xffffff))): x = 580 + i * 110; a.poly([(x - 44, 210), (x + 44, 210), (x + 32, 470), (x - 32, 470)], 0xffffff); a.poly([(x - 40, 250), (x + 40, 250), (x + 30, 464), (x - 30, 464)], c); a.rect(x - 50, 196, x + 50, 216, 0xe8e8e8, 6); a.line([(x + 8, 300), (x + 24, 140)], k, 9); [a.rect(x - 24 + 20 * j, 262 + 14 * j, x - 6 + 20 * j, 280 + 14 * j, mixc(rgb(c), (255, 255, 255), 0.5), 4) for j in range(2)]
    for n, f in (('menu1', m1), ('menu2', m2), ('menu3', m3)): board(n, 900, 600, 0xfff6e2, f)
    def ph1(a): a.grad(0, 0, 600, 450, 0xe8c998, 0xc79a62); a.rect(0, 330, 600, 450, 0x9a5a34); [a.rect(40 + 130 * i, 60, 140 + 130 * i, 180, 0xf0dcb8, 4, 0x7a4a28, 6) for i in range(4)]; bust(a, 210, 230, 52, 0xf4f1ea, **TONY); pizza(a, 420, 260, 120, seed=3); a.rect(0, 410, 600, 450, 0xfff6e2); a.text('OPENING DAY, 1987', 300, 431, 26, 0x5a3018)
    def ph2(a): a.grad(0, 0, 600, 450, 0x9fd0ea, 0xe8f2e0); a.rect(0, 340, 600, 450, 0x6fae4f); bust(a, 200, 220, 48, 0xf4f1ea, **TONY); bust(a, 400, 236, 44, 0xb58ac8, **VO); a.poly([(268, 330), (332, 330), (322, 390), (278, 390)], 0xd9a441); a.oval(300, 320, 40, 26, 0xf2c14e); a.rect(0, 410, 600, 450, 0xfff6e2); a.text('1ST PLACE. GRANDMA WAS THE JUDGE.', 300, 431, 24, 0x5a3018)
    def ph3(a): a.grad(0, 0, 600, 450, 0x4a3a5a, 0xc87a4a); bust(a, 300, 236, 74, 0xe03a2f, **BRUTUS); [pizza(a, 70 + 460 * (i % 2), 110 + 110 * (i // 2), 60, seed=i) for i in range(4)]; a.rect(0, 410, 600, 450, 0xfff6e2); a.text('RECORD: 11 PIZZAS. STILL HUNGRY.', 300, 431, 24, 0x5a3018)
    def ph4(a): a.rect(0, 0, 450, 600, 0xf4f1ea); a.rect(24, 24, 426, 576, None, 0, 0xd22c2c, 6); a.text('BANNED', 225, 90, 76, 0xd22c2c); a.rect(75, 150, 375, 450, 0xcfd6dd); bust(a, 225, 270, 66, 0xd98a2a, **BIX); a.rect(0, 452, 450, 570, 0xf4f1ea); a.rect(21, 440, 27, 579, 0xd22c2c); a.rect(423, 440, 429, 579, 0xd22c2c); a.rect(24, 573, 426, 579, 0xd22c2c); a.text('(UNTIL HE PAYS)', 225, 500, 32, 0x222222); a.text('TAB: $214.75', 225, 545, 30, 0xd22c2c)
    for n, f, w, h in (('photo_open', ph1, 600, 450), ('photo_prize', ph2, 600, 450), ('photo_record', ph3, 600, 450), ('banned', ph4, 450, 600)): board(n, w, h, 0xffffff, f, 0.5)
    def grade(a): a.rect(10, 10, 390, 510, None, 6, 0x1f4fa0, 5); a.text('HEALTH INSPECTION', 200, 52, 30, 0x1f4fa0, 350); a.text('B+', 200, 230, 210, 0x1f8a4a); a.text('"THE RAT WAS POLITE"', 200, 390, 24, 0x333333, 350); a.text('CITY OF BRICKVILLE', 200, 450, 24, 0x1f4fa0); 
    board('grade', 400, 520, 0xfbfaf4, grade, 0.6)
    def tick(a):
        a.text('ORDER 47', 100, 26, 24, 0x222222); rnd = random.Random(3); [a.line([(18, 56 + i * 19), (rnd.uniform(90, 180), 56 + i * 19)], 0x444466, 4) for i in range(8)]; a.text('RUSH!', 100, 232, 36, 0xd22c2c)
    board('ticket', 200, 260, 0xfffbe8, tick)
    def lid(a): a.rays(300, 300, 460, 0xf2e4c8, 16); a.oval(300, 270, 190, None, 0xb3201f); a.oval(300, 270, 178, None, 0xfff6e2); slice_(a, 300, 250, 105); a.text("TONY'S", 300, 508, 92, 0xb3201f); a.text('HOT. FAST. NOT MY FAULT.', 300, 566, 26, 0x1f6b3f)
    board('boxlid', 600, 600, 0xfaf0dc, lid)
    def juke(a):
        a.grad(0, 0, 600, 400, 0x2a1040, 0x7a1f6a); a.text('PICK A TUNE', 300, 40, 40, 0xffe28a); rows = ('A1 PIZZA MY HEART', 'A2 BLOCK PARTY', 'A3 CRUST ISSUES', 'A4 SLICE SLICE BABY', 'B1 DOUGH RE MI', 'B2 HEAVY LIFTING', 'B3 RENT FREE', 'B4 ELEVATOR BLUES')
        for i, t in enumerate(rows): x, y = 20 + 290 * (i // 4), 80 + 76 * (i % 4); a.rect(x, y, x + 270, y + 62, 0xfff6e2, 8); a.rect(x, y + 25, x + 270, y + 37, (0xe63946, 0x2ec4b6)[i % 2]); a.text(t, x + 135, y + 14, 19, 0x222222, 250); a.text('THE CUBES' if i % 2 else 'LIL BRICK', x + 135, y + 50, 16, 0x555555)
    board('jukebox', 600, 400, 0, juke)
    def cloth(a): [a.rect(i * 32, j * 32, i * 32 + 32, j * 32 + 32, 0xd22f35 if (i + j) % 2 == 0 and i % 2 == 0 else 0xe98a8a if (i % 2 == 0) != (j % 2 == 0) else 0xffffff) for i in range(8) for j in range(8)]
    board('gingham', 256, 256, 0xffffff, cloth)
    def match(a):
        a.grad(0, 0, 640, 360, 0x3fae4f, 0x2a8a3c); [a.rect(i * 80, 60, i * 80 + 40, 360, 0x46b957) for i in range(8)]; a.line([(320, 60), (320, 360)], 0xffffff, 3); a.oval(320, 210, 60, 45, None, 0xffffff, 3); a.rect(0, 0, 640, 60, 0x6a7a8a); rnd = random.Random(2); [a.rect(i * 13, 8 + 16 * j, i * 13 + 9, 18 + 16 * j, rnd.choice((0xe63946, 0xffd23f, 0xffffff, 0x3a86c8, 0xf2c6a0)), 2) for i in range(50) for j in range(3)]
        for i, (x, y) in enumerate(((140, 160), (240, 260), (300, 150), (420, 240), (500, 170), (560, 290), (90, 270))): c = 0xe63946 if i % 2 else 0xffffff; a.rect(x - 11, y, x + 11, y + 26, c, 3); a.rect(x - 9, y - 18, x + 9, y, 0xd9a27c, 3); a.rect(x - 9, y + 26, x - 2, y + 40, 0x222222); a.rect(x + 2, y + 26, x + 9, y + 40, 0x222222)
        a.oval(350, 290, 8, None, 0xffffff); a.rect(20, 14, 220, 50, 0x111318, 6); a.text('BRK 2 - 2 CUB', 120, 32, 22, 0xffffff); a.rect(230, 14, 300, 50, 0xe63946, 6); a.text("89'", 265, 32, 22, 0xffffff); a.rect(0, 326, 640, 360, 0x111318); a.text('BREAKING: LOCAL MAN STILL OWES PIZZA', 320, 343, 20, 0xffd23f)
    board('tv_match', 640, 360, 0, match)


def market():
    def reg(a): a.rect(0, 0, 480, 60, 0x1b8a4b); a.text('BRICK MART', 20, 31, 30, 0xffffff, al='l'); a.text('LANE 2', 460, 31, 26, 0xc8f4d8, al='r'); prices(a, 20, 92, 440, (('BANANA x1', '0.19'), ('BANANA x1', '0.19'), ('CHONK COOKIES', '3.49'), ('GAINZ 40G', '8.99'), ('COUPON (EXPIRED)', '-0.00')), 22, 0x222222, 0x222222, 32, False); a.rect(0, 262, 480, 320, 0x111318); a.text('TOTAL', 20, 292, 30, 0xffffff, al='l'); a.text('$12.86', 460, 292, 38, 0x7dff9a, al='r')
    board('register', 480, 320, 0xf6faf7, reg)
    def regt(a): a.rect(0, 0, 480, 60, 0xb3201f); a.text("TONY'S PIZZA", 20, 31, 30, 0xffffff, al='l'); a.text('TABLE 4', 460, 31, 26, 0xffdcd2, al='r'); prices(a, 20, 92, 440, (('MARGHERITA', '11.00'), ('THE BRUTUS (XXL)', '24.00'), ('EXTRA CHEESE', '2.50'), ('EXTRA EXTRA CHEESE', '2.50'), ('OPINION ON CRUST', '5.00')), 22, 0x222222, 0x222222, 32, False); a.rect(0, 262, 480, 320, 0x111318); a.text('TOTAL', 20, 292, 30, 0xffffff, al='l'); a.text('$45.00', 460, 292, 38, 0xffd166, al='r')
    board('register_t', 480, 320, 0xfff8ef, regt)
    def promo(t, big, sub, c0, c1, fk):
        def f(a): a.grad(0, 0, 500, 700, c0, c1); a.rays(250, 380, 520, mixc(rgb(c0), (255, 255, 255), 0.2), 16); a.text(t, 250, 78, 64, 0xffffff, 450, out=0x222222, ow=5); c = A(CW, CH); product(c, *fk); im = c.im.resize((int(CW * 1.05 * SS), int(CH * 1.05 * SS)), Image.LANCZOS).rotate(8, expand=True, fillcolor=None); m = Image.new('L', c.im.size, 255).resize((int(CW * 1.05 * SS), int(CH * 1.05 * SS))).rotate(8, expand=True); a.im.paste(im, (int(90 * SS), int(140 * SS)), m); a.oval(380, 500, 108, None, 0xffe600); a.oval(380, 500, 98, None, None, 0xd22c2c, 5); a.text(big, 380, 488, 84, 0xd22c2c, 176); a.text(sub, 380, 546, 24, 0x222222, 170); a.text('BRICK MART: STACKED WITH SAVINGS', 250, 664, 24, 0xffffff, 460)
        return f
    for n, x in (('promo1', ('CHIP HAPPENS', '2/$5', 'WHILE IT LASTS', 0xff9f1c, 0xd62828, (1, 2))), ('promo2', ('BRUTUS SIZE', '$8.99', 'PER HANDFUL', 0x2a6fd0, 0x14305f, (0, 7))), ('promo3', ('MILK IT', '$1.99', 'MOO.', 0x4ac0f0, 0x1f6fd0, (5, 4)))): board(n, 500, 700, 0, promo(*x))
    def tag(a): a.rect(0, 0, 240, 34, 0xd22c2c); a.text('ROLLBACK-ISH', 120, 18, 20, 0xffffff); a.text('2.49', 120, 80, 72, 0x222222); a.text('was 2.48', 120, 128, 18, 0x777777)
    board('pricetag', 240, 144, 0xffe600, tag)
    MAG = (('FLEX', 'WHY YOUR ARMS LIE TO YOU', 0xe63946, BRUTUS, 0xe03a2f), ('GOSSIP', 'WHO ATE THE 12TH PIZZA?', 0xff4f9a, VO, 0xb58ac8), ('SCHEMES', '9 PLANS THAT ALMOST WORKED', 0xffc21a, BIX, 0xd98a2a), ('DOUGH', 'TONY OPENS UP. ABOUT YEAST.', 0x1f8a4a, TONY, 0xf4f1ea), ('LANDLORD', 'RENT: IS MORE ENOUGH?', 0x3a56a4, SIND, 0x55606e), ('CRIME!', 'POLICE SEEK MISSING SODA', 0x222831, dict(skin=0x9a6544, hair=0x1a1210, hat='cop', mood='flat'), 0x1c3f7a))
    a = A(300 * 6, 400)
    for i, (t, s, c, who, sh) in enumerate(MAG): b = A(300, 400, c); b.halft(0, 100, 300, 400, mixc(rgb(c), (255, 255, 255), 0.25), 16, 5); bust(b, 150, 205, 62, sh, **who); b.rect(0, 0, 300, 86, mixc(rgb(c), (0, 0, 0), 0.25)); b.text(t, 150, 45, 74, 0xffffff, 280); w = s.split(); m = len(w) // 2; b.rect(0, 318, 300, 400, 0x111318); b.text(' '.join(w[:m]), 150, 342, 26, 0xffe600, 280); b.text(' '.join(w[m:]), 150, 374, 26, 0xffffff, 280); a.im.paste(b.im, (300 * i * SS, 0))
    a.save('magazines')
    def notice(a):
        a.rect(0, 0, 800, 560, 0xc08a52); rnd = random.Random(5); [a.oval(rnd.randrange(800), rnd.randrange(560), rnd.uniform(1, 3), None, rnd.choice((0xa8743e, 0xd8a56c))) for _ in range(1400)]
        for x, y, w, h, c, L in ((30, 30, 210, 260, 0xffffff, ('LOST', 'MY PATIENCE', 'IF FOUND:', '- THE SUPER')), (270, 24, 230, 170, 0xffe600, ('STRONG MAN', 'WILL CARRY', 'ANYTHING', 'ASK: BRUTUS')), (530, 40, 240, 230, 0xffb3c6, ("GRANNY'S BINGO", 'SUNDAY 5 PM', 'NO CHEATING', '(BIX)')), (50, 320, 250, 200, 0x9fe0ff, ('GUITAR LESSONS', 'BY A GUY', 'WHO SOLD', 'HIS GUITAR')), (330, 230, 190, 290, 0xffffff, ('FOUND:', '1 DOG', 'HE FOUND', 'ME, REALLY')), (550, 300, 220, 220, 0xc8f0a8, ('GET RICH', 'BY FRIDAY!', 'ASK BIX', '(CASH ONLY)'))):
            a.rect(x + 5, y + 6, x + w + 5, y + h + 6, 0x8a5f34); a.rect(x, y, x + w, y + h, c); [a.text(t, x + w / 2, y + 40 + i * (h - 70) / 3, 34 if i == 0 else 24, 0xc0282a if i == 0 else 0x222222, w - 20) for i, t in enumerate(L)]; a.oval(x + w / 2, y + 9, 8, None, 0xe03a2f)
    board('corkboard', 800, 560, 0, notice)
    def weather(a): a.grad(0, 0, 640, 360, 0x1f6fd0, 0x7fc4ff); a.text('BRICKVILLE 5-DAY', 320, 40, 38, 0xffffff); [(a.rect(24 + 121 * i, 80, 132 + 121 * i, 320, 0xffffff, 12), a.text(d, 78 + 121 * i, 108, 28, 0x1f4fa0), a.oval(78 + 121 * i, 184, 34, None, 0xffc21a) if s else [a.oval(78 + 121 * i + q, 184 + r, 24, None, 0x9fb4c8) for q, r in ((-18, 6), (0, -8), (18, 6))], a.text(t, 78 + 121 * i, 276, 40, 0x222222)) for i, (d, s, t) in enumerate((('MON', 1, '72'), ('TUE', 1, '74'), ('WED', 0, '61'), ('THU', 0, '58'), ('FRI', 1, '80')))]
    board('tv_weather', 640, 360, 0, weather)


def gym():
    def q1(a): a.rect(0, 0, 600, 850, 0x15161a); a.poly([(0, 0), (600, 0), (600, 300), (0, 430)], 0xffc21a); a.text('LIFT', 300, 110, 190, 0x15161a, 540); a.text('IT.', 300, 262, 150, 0x15161a); barbell(a, 300, 540, 250, 0xffffff, -0.14); a.text('PUT IT BACK.', 300, 742, 70, 0xffc21a, 540); a.text('SERIOUSLY. PUT IT BACK.', 300, 804, 26, 0xffffff)
    def q2(a): a.grad(0, 0, 600, 850, 0x0f3f8f, 0x06122c); a.rays(300, 400, 700, 0x174fa8, 16); bust(a, 300, 340, 118, 0xe03a2f, **BRUTUS); a.rect(0, 640, 600, 850, 0x0a0f1c); a.text('MEMBER OF', 300, 690, 58, 0xffffff); a.text('THE MONTH', 300, 748, 58, 0xffc21a); a.text('(ALL 12 MONTHS)', 300, 808, 32, 0x9fb8e8)
    def q3(a): a.rect(0, 0, 600, 850, 0xf2efe6); a.rect(30, 30, 570, 820, None, 0, 0x15161a, 8); a.text('GYM RULES', 300, 96, 78, 0x15161a, 480); [(a.oval(80, 190 + i * 92, 28, None, 0xe03a2f), a.text(str(i + 1), 80, 190 + i * 92, 32, 0xffffff), a.text(t, 126, 190 + i * 92, 34, 0x15161a, 420, al='l')) for i, t in enumerate(('WIPE THE BENCH', 'NO DROPPING WEIGHTS', 'NO DROPPING PEOPLE', 'SHIRTS ARE A LAW', 'NAPS: 5 MIN MAX', 'BRUTUS SPOTS FREE', 'BIX PAYS DOUBLE'))]
    def q4(a):
        a.rect(0, 0, 800, 560, 0x15161a); a.rect(0, 0, 800, 84, 0xffc21a); a.text('THIS WEEK', 30, 44, 54, 0x15161a, al='l'); a.text('COACH', 770, 44, 34, 0x15161a, al='r')
        for i, (d, t, c) in enumerate((('MON', 'LEGS', 'BRUTUS'), ('TUE', 'MORE LEGS', 'BRUTUS'), ('WED', 'STAIRS (NO ELEVATOR)', 'BRUTUS'), ('THU', 'PIZZA CARRY', 'TONY'), ('FRI', 'YOGA, BUT LOUD', 'BRUTUS'))): y = 128 + i * 88; a.rect(20, y - 34, 780, y + 40, 0x24262c if i % 2 else 0x2f3239, 8); a.text(d, 44, y + 3, 40, 0xffc21a, al='l'); a.text(t, 170, y + 3, 38, 0xffffff, 380, al='l'); a.text(c, 756, y + 3, 32, 0x9fb8e8, al='r')
    for n, f, w, h in (('gym_lift', q1, 600, 850), ('gym_member', q2, 600, 850), ('gym_rules', q3, 600, 850), ('gym_week', q4, 800, 560)): board(n, w, h, 0, f)
    def tread(a): a.rect(0, 0, 480, 270, 0x0a0f1c); [a.rect(20 + i * 29, 250 - (40 + 90 * abs(math.sin(i * 0.7))), 42 + i * 29, 250, 0x38b6ff if i < 9 else 0x1c3a5a, 3) for i in range(15)]; a.text('07:42', 24, 40, 50, 0xffffff, al='l'); a.text('SPEED 6.0', 456, 34, 24, 0xffc21a, al='r'); a.text('412 KCAL = 1 SLICE', 456, 66, 20, 0x7dff9a, al='r')
    board('scr_tread', 480, 270, 0, tread)
    def music(a): a.grad(0, 0, 640, 360, 0x3a0f5a, 0x0a0a1c); [a.rect(40 + i * 28, 300 - 200 * abs(math.sin(i * 1.3) * math.cos(i * 0.4)), 60 + i * 28, 300, mixc((255, 79, 154), (56, 182, 255), i / 20), 4) for i in range(20)]; a.text('GYM MIX: 1 SONG, 9 HOURS', 320, 334, 26, 0xffffff); a.text('HEAVY LIFTING', 320, 40, 40, 0xffe600)
    board('scr_music', 640, 360, 0, music)
    def signin(a): a.rect(0, 0, 480, 300, 0x15161a); a.text('IRON BLOCK', 240, 50, 50, 0xffc21a); a.rect(40, 90, 440, 150, 0x2f3239, 8); a.text('MEMBER: BIX', 60, 121, 30, 0xffffff, al='l'); a.rect(40, 170, 440, 230, 0xb3201f, 8); a.text('LAST VISIT: NEVER', 240, 201, 30, 0xffffff); a.text('SCAN CARD', 240, 266, 28, 0x9fb8e8)
    board('scr_signin', 480, 300, 0, signin)


def home():
    def rich(a): a.grad(0, 0, 600, 850, 0x1b8a4b, 0x0a4a28); a.rays(300, 430, 700, 0x229a56, 18); a.text('GET RICH', 300, 90, 110, 0xffe600, 550, out=0x0a2a18, ow=6); a.text('BY FRIDAY', 300, 184, 84, 0xffffff, 540, out=0x0a2a18, ow=5); bust(a, 300, 400, 90, 0xd98a2a, **BIX); [(a.rect(x, y, x + 110, y + 54, 0xb8e8a8, 5, 0x2a7a3a, 4), a.text('$', x + 55, y + 27, 40, 0x2a7a3a)) for x, y in ((40, 270), (440, 300), (70, 560), (420, 580), (250, 640))]; a.text('CHAPTER 1: BORROW $20', 300, 780, 34, 0xffffff)
    def mov(a): a.grad(0, 0, 600, 850, 0x0a1438, 0xc8441f); a.oval(300, 420, 210, None, 0xffb84a); [a.rect(40 + i * 66, 520 - (i * 37 % 120), 100 + i * 66, 700, 0x120c18) for i in range(8)]; a.rect(0, 690, 600, 850, 0x120c18); a.rect(230, 330, 370, 640, 0x120c18, 12); a.rect(252, 240, 348, 336, 0x120c18, 12); [a.rect(264 + 46 * i, 280, 288 + 46 * i, 292, 0xff3b2f) for i in range(2)]; a.text('BLOCK', 300, 84, 130, 0xffffff, 540); a.text('BUSTER 4', 300, 190, 84, 0xffb84a, 540); a.text('THIS TIME, HE BENDS HIS KNEES', 300, 756, 28, 0xffffff, 540); a.text('IN CINEMAS SOMEWHERE', 300, 806, 24, 0x9a8a9a)
    def game(a):
        a.grad(0, 0, 640, 360, 0x3a1f6e, 0xf0688a); a.oval(500, 150, 70, None, 0xffc46b); [a.rect(40 + i * 78, 230 - (i * 53 % 90), 92 + i * 78, 330, 0x2a1650) for i in range(8)]; a.rect(0, 300, 640, 360, 0x14313a); a.rect(0, 296, 640, 304, 0x35e0c8)
        for x, y, w in ((170, 214, 150), (380, 150, 140), (540, 236, 90)): a.rect(x, y, x + w, y + 14, 0x35e0c8, 5); a.rect(x + 6, y + 14, x + w - 6, y + 22, 0x14313a, 3)
        for x, y in ((205, 190), (255, 190), (410, 126), (460, 126)): a.poly([(x - 15, y - 12), (x + 15, y - 12), (x, y + 18)], 0xffc94a); a.rect(x - 17, y - 17, x + 17, y - 9, 0xb86a2a, 4); a.oval(x, y - 1, 4, None, 0xd8322f)
        a.rect(558, 214, 612, 221, 0xe8eef2, 2); [a.rect(x, 200, x + 13, 235, 0xffe600, 4) for x in (554, 603)]; a.rect(84, 236, 128, 296, 0xd8322f, 6); a.rect(88, 202, 124, 238, 0xe8b48c, 5); a.rect(86, 200, 126, 210, 0xf7f7f4, 3); a.rect(124, 244, 152, 254, 0xe8b48c, 4)
        a.text('GAINS QUEST', 320, 28, 30, 0xffffff, out=0x1a0c38, ow=3); a.text('REPS 000012', 16, 60, 22, 0xffe600, al='l', out=0x1a0c38, ow=2); a.text('SNACKS: 0.5', 624, 60, 22, 0xffe600, al='r', out=0x1a0c38, ow=2)
    def lap(a): a.rect(0, 0, 640, 400, 0xf4f6fa); a.rect(0, 0, 640, 40, 0x2f3a4a); [a.oval(22 + 22 * i, 20, 6, None, c) for i, c in enumerate((0xff5f57, 0xfebc2e, 0x28c840))]; a.rect(110, 8, 600, 32, 0xffffff, 10); a.text('howtopayrentwithoutmoney.biz', 350, 20, 17, 0x444444); a.text('17 WAYS TO PAY RENT', 320, 92, 44, 0x1f4fa0, 590); a.text('(NUMBER 9 IS A GOAT)', 320, 134, 24, 0x666666); a.rect(30, 170, 300, 370, 0xc8f0a8, 8); a.oval(165, 270, 56, 40, 0xffffff); a.oval(210, 235, 24, 20, 0xffffff); a.poly([(200, 218), (194, 190), (210, 216)], 0x9a8a6a); a.poly([(214, 216), (222, 188), (225, 218)], 0x9a8a6a); a.oval(216, 232, 4, None, 0x111111); [a.rect(140 + 30 * i, 300, 150 + 30 * i, 340, 0xe8e8e8) for i in range(3)]; [a.rect(330, 180 + i * 34, 330 + (270, 240, 280, 200, 250)[i], 198 + i * 34, 0xc8d0dc, 6) for i in range(5)]
    def bill(a): a.text('RENT', 200, 80, 110, 0xd22c2c); a.text('IS DUE', 200, 170, 70, 0xd22c2c); a.rect(40, 220, 360, 226, 0x222222); a.text('3 MONTHS LATE', 200, 262, 34, 0x222222); a.text('APT 3B: BIX & BRUTUS', 200, 312, 28, 0x222222, 340); a.text('I CAN HEAR YOU', 200, 400, 32, 0x222222); a.text('BREATHING.', 200, 440, 32, 0x222222); a.text('- THE SUPER', 200, 496, 28, 0x555555)
    def elev(a): a.rect(14, 14, 586, 386, None, 0, 0x222222, 8); a.text('OUT OF ORDER', 300, 110, 82, 0xd22c2c, 540); a.text('SINCE 1994', 300, 190, 46, 0x222222); a.text('STAIRS ARE FREE', 300, 268, 48, 0x222222, 540); a.text('(FOR NOW) - THE SUPER', 300, 334, 30, 0x555555)
    def rules(a): a.rect(16, 16, 584, 834, None, 0, 0x6a4a2a, 6); a.text('HOUSE RULES', 300, 90, 68, 0x3a2412, 520); [a.text(t, 60, 190 + i * 78, 32, 0x3a2412, 480, al='l') for i, t in enumerate(('1. NO NOISE.', '2. NO PETS. NO GOATS.', '3. NO DUMBBELLS AFTER 9.', '4. NO DUMBBELLS BEFORE 9.', '5. RENT IS NOT OPTIONAL.', '6. BIX: NO.', '7. BRUTUS: PLEASE DUCK.'))]; a.text('- THE SUPER', 540, 780, 32, 0xb3201f, al='r')
    def cal(a): a.rect(0, 0, 400, 180, 0x3a86c8); a.poly([(0, 180), (120, 60), (200, 140), (290, 40), (400, 180)], 0xffffff); a.rect(0, 180, 400, 520, 0xffffff); a.text('MARCH', 200, 212, 40, 0xd22c2c); [a.text(str(i + 1), 36 + 55 * (i % 7), 262 + 50 * (i // 7), 24, 0x333333) for i in range(31)]; [a.line([(20 + 55 * k, 246), (52 + 55 * k, 278)], 0xd22c2c, 4) for k in range(7)]; a.oval(36 + 55 * 4, 312, 24, None, None, 0xd22c2c, 4); a.text('RENT!', 36 + 55 * 4, 342, 15, 0xd22c2c)
    def kid(a): a.rect(0, 0, 500, 400, 0xffffff); a.rect(0, 300, 500, 400, 0x8ad06a); a.oval(420, 80, 44, None, 0xffd23f); a.rect(110, 150, 230, 310, 0xe03a2f, 6); a.rect(135, 80, 205, 150, 0xdfa06a, 6); a.rect(290, 230, 350, 310, 0xd98a2a, 6); a.rect(296, 176, 344, 230, 0xd9a27c, 6); a.text('ME + BIX', 230, 40, 44, 0x3a56d4); a.line([(230, 230), (290, 250)], 0xdfa06a, 12); a.text('BEST FREND', 250, 364, 36, 0xffffff)
    def news(a): a.text('THE BRICKVILLE BRICK', 300, 46, 48, 0x222222, 560); a.rect(20, 78, 580, 82, 0x222222); a.text('PIZZA THIEF STRIKES AGAIN', 300, 122, 40, 0x222222, 560); a.rect(20, 160, 330, 420, 0xb8b4a8); a.at(0, 0); head(a, 175, 290, 60, skin=0xd8d4c8, hair=0x444444, mood='flat'); [a.rect(350, 170 + i * 22, 350 + 230 - (i * 37 % 50), 180 + i * 22, 0x8a867a) for i in range(12)]; [a.rect(20, 450 + i * 22, 580 - (i * 61 % 90), 460 + i * 22, 0x8a867a) for i in range(12)]; a.text('POLICE: "HE LEFT CRUMBS"', 300, 742, 34, 0x222222, 560)
    for n, f, w, h, c, wr in (('rich', rich, 600, 850, 0, 0.3), ('movie', mov, 600, 850, 0, 0.3), ('tv_game', game, 640, 360, 0, 0), ('scr_laptop', lap, 640, 400, 0, 0), ('rentdue', bill, 400, 540, 0xfff3a8, 0.5), ('elevator', elev, 600, 400, 0xffffff, 0.6), ('houserules', rules, 600, 850, 0xf6ecd4, 0.8), ('calendar', cal, 400, 520, 0xffffff, 0), ('drawing', kid, 500, 400, 0xffffff, 0.3), ('newspaper', news, 600, 800, 0xe9e5d8, 0.7)): board(n, w, h, c, f, wr)
    def art(a): rnd = random.Random(8); a.rect(0, 0, 700, 500, 0xf0e4cc); [a.rect(x, y, x + w, y + h, c, 4) for x, y, w, h, c in ((60, 70, 210, 260, 0x1f6f78), (240, 160, 200, 260, 0xe3a72f), (420, 60, 220, 180, 0xd8572a), (480, 270, 150, 170, 0x22313f), (120, 360, 140, 90, 0xe8c7b0))]; a.oval(430, 190, 60, None, 0xf8f4ea)
    def land(a): a.grad(0, 0, 700, 500, 0xffc48a, 0xfbe6c8); a.oval(500, 170, 60, None, 0xff8a4a); a.poly([(0, 330), (170, 170), (330, 320), (480, 210), (700, 350), (700, 500), (0, 500)], 0x4a8a92); a.poly([(0, 400), (240, 310), (460, 400), (700, 330), (700, 500), (0, 500)], 0x2a5a62); a.poly([(0, 450), (400, 420), (700, 460), (700, 500), (0, 500)], 0x17383f)
    board('art1', 700, 500, 0, art); board('art2', 700, 500, 0, land)


def streets():
    """Traffic plates, murals, posters and billboards of the open town."""
    W, K, G_, R, Y = 0xffffff, 0x15161a, 0x12704a, 0xc8202a, 0xffc21a
    def octo(a): P = [(math.cos(math.radians(22.5 + 45 * i)), math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]; a.poly([(200 + 214 * x, 200 + 214 * y) for x, y in P], W); a.poly([(200 + 198 * x, 200 + 198 * y) for x, y in P], R); a.text('STOP', 200, 204, 142, W, 330)
    board('st_stop', 400, 400, W, octo)
    def spd(a): a.rect(8, 8, 292, 372, None, 12, K, 6); a.text('SPEED', 150, 58, 66, K, 240); a.text('LIMIT', 150, 118, 66, K, 220); a.text('25', 150, 252, 210, K, 250)
    board('st_speed', 300, 380, W, spd, 0.4)
    def nop(a): a.rect(8, 8, 292, 372, None, 12, R, 6); a.text('P', 150, 108, 150, K); a.oval(150, 104, 84, None, None, R, 15); a.line([(92, 46), (208, 162)], R, 15); a.text('NO PARKING', 150, 232, 60, R, 256); a.text('ANY TIME', 150, 286, 44, R, 230); a.poly([(60, 334), (100, 312), (100, 326), (200, 326), (200, 312), (240, 334), (200, 356), (200, 342), (100, 342), (100, 356)], R)
    board('st_nopark', 300, 380, W, nop, 0.4)
    def one(a): a.rect(6, 6, 474, 154, None, 8, W, 5); a.poly([(30, 58), (350, 58), (350, 24), (456, 80), (350, 136), (350, 102), (30, 102)], W); a.text('ONE WAY', 186, 81, 40, K, 280)
    board('st_oneway', 480, 160, K, one)
    def walkm(a, kids=False):
        a.poly([(200, 4), (396, 200), (200, 396), (4, 200)], K); a.poly([(200, 16), (384, 200), (200, 384), (16, 200)], Y if not kids else 0xc8f000)
        for x, k in (((150, 1.0), (246, 0.78)) if kids else ((200, 1.25),)): y = 200 + (1.25 - k) * 40; a.oval(x, y - 66 * k, 17 * k, None, K); a.line([(x, y - 44 * k), (x - 4 * k, y + 14 * k)], K, 26 * k); a.line([(x - 4 * k, y + 10 * k), (x + 24 * k, y + 66 * k)], K, 14 * k); a.line([(x - 4 * k, y + 10 * k), (x - 28 * k, y + 64 * k)], K, 14 * k); a.line([(x, y - 34 * k), (x + 30 * k, y - 4 * k)], K, 10 * k); a.line([(x, y - 34 * k), (x - 28 * k, y + 2 * k)], K, 10 * k)
    board('st_ped', 400, 400, K, walkm); board('st_school', 400, 400, K, lambda a: walkm(a, True))
    def bump(a): a.poly([(200, 4), (396, 200), (200, 396), (4, 200)], K); a.poly([(200, 16), (384, 200), (200, 384), (16, 200)], Y); a.text('BUMP', 200, 172, 84, K, 250); a.text('(SORRY)', 200, 250, 44, K, 200)
    board('st_bump', 400, 400, K, bump)
    def bike(a): a.rect(8, 8, 292, 292, None, 14, W, 5); [a.oval(x, 180, 46, None, None, W, 10) for x in (88, 212)]; a.line([(88, 180), (128, 110), (196, 110), (212, 180)], W, 10); a.line([(128, 110), (150, 180), (196, 110)], W, 10); a.line([(88, 180), (150, 180)], W, 10); a.line([(196, 110), (188, 84), (214, 80)], W, 10); a.line([(112, 100), (142, 100)], W, 12); a.text('BIKE ROUTE', 150, 262, 40, W, 250)
    board('st_bike', 300, 300, G_, bike)
    def parks(a): a.rect(10, 10, 590, 290, None, 18, 0xf3e2b0, 7); a.text('BRICKVILLE PARK', 300, 92, 66, 0xf3e2b0, 520); a.text('DUCKS HAVE RIGHT OF WAY', 300, 168, 40, 0xffd76a, 500); a.text('OPEN DAWN TO DUSK', 300, 232, 32, 0xf3e2b0, 420)
    board('st_park', 600, 300, 0x2f5a34, parks, 0.3)
    def fair(a): a.rays(300, 300, 520, 0xffb52e, 20); a.rect(12, 12, 588, 288, None, 20, 0xffffff, 8); a.text('FUNLAND', 300, 100, 130, 0xc8202a, 500, out=0xffffff, ow=8); a.text('NEXT RIGHT', 300, 208, 76, 0x1f3f8f, 440, out=0xffffff, ow=6)
    board('st_fair', 600, 300, 0xffd84a, fair, 0.2)
    # murals and painted walls
    def greet(a):
        a.grad(0, 0, 1600, 520, 0x2a9d8f, 0xf6c04a); a.oval(1330, 210, 150, None, 0xff8a3d); a.rays(1330, 210, 900, 0xf7b045, 22); a.oval(1330, 210, 120, None, 0xffe08a); a.poly([(0, 520), (0, 430), (240, 330), (520, 450), (820, 340), (1180, 460), (1600, 360), (1600, 520)], 0x1f5f55)
        [a.rect(980 + 62 * i, 430 - h, 1036 + 62 * i, 520, c) for i, (h, c) in enumerate(((90, 0xc8502f), (150, 0xe9e0cc), (110, 0x5aa9e6), (190, 0xc65a3f), (80, 0xf39ab0), (140, 0x8fc9a3), (100, 0xf0c069), (160, 0x8a5fb0), (70, 0xc65a3f)))]
        a.text('GREETINGS FROM', 70, 92, 62, W, al='l', out=0x173a35, ow=5); L = [0xe63946, 0xffb703, 0x3a86c8, 0xf4f1ea, 0x8ac926, 0xff7f51, 0x6a4c93, 0x2ec4b6, 0xf28482, 0xffd23f]; x = 66
        for i, c in enumerate('BRICKVILLE'): w = 118 if c not in 'I' else 62; a.text(c, x + w / 2 + 7, 262, 190, 0x173a35); a.text(c, x + w / 2, 254, 190, L[i], out=W, ow=7); x += w
        a.text('POPULATION: ENOUGH', 74, 418, 44, 0xffe9b8, al='l')
    board('mural_greet', 1600, 520, 0x2a9d8f, greet, 0.9, 3)
    def pigeon(a):
        a.grad(0, 0, 1400, 520, 0xf28482, 0xf6bd60); [a.oval(120 + 210 * i, 60 + 34 * (i % 3), 70 + 12 * (i % 2), 26, 0xffe9d0) for i in range(7)]
        a.oval(560, 300, 250, 150, 0x7d8ca8); a.poly([(330, 300), (120, 220), (150, 350), (350, 380)], 0x5d6b88); a.oval(790, 170, 96, None, 0x8f9dba); a.poly([(700, 200), (860, 230), (790, 380), (640, 330)], 0x4f9a8a); a.oval(818, 150, 30, None, 0xffa63d); a.oval(822, 150, 15, None, K); a.poly([(872, 158), (968, 190), (872, 206)], 0xf3d9a0); [a.line([(x, 440), (x - 6, 505)], 0xd2603a, 13) for x in (520, 610)]; a.poly([(380, 260), (640, 230), (600, 370), (420, 390)], 0x4b5872)
        a.rect(770, 40, 850, 82, 0xffd23f, 8); a.poly([(770, 42), (780, 4), (796, 40), (812, 0), (828, 40), (842, 4), (850, 42)], 0xffd23f); a.text('THE MAYOR', 1120, 210, 90, W, 440, out=0x5a2a3a, ow=6); a.text('(HE WON FAIR AND SQUARE)', 1120, 300, 40, 0x5a2a3a, 440)
    board('mural_pigeon', 1400, 520, 0xf28482, pigeon, 0.9, 5)
    def ghost(a): a.rect(20, 20, 1380, 500, None, 0, 0xf0e2c4, 12); a.text("TONY'S", 440, 170, 230, 0xf6e7c6, 720); a.text('PIZZA & PASTA', 440, 330, 96, 0xe9b84f, 720); a.text('EST. 1962 - SAME OVEN, SAME SPOON', 440, 430, 42, 0xf0e2c4, 720); pizza(a, 1110, 262, 200, missing=1)
    board('mural_tony', 1400, 520, 0x8f3326, ghost, 1.6, 7)
    def shapes(a):
        rnd = random.Random(4); C = [0xe63946, 0xffb703, 0x3a86c8, 0x2ec4b6, 0xff7f51, 0x6a4c93, 0xf4f1ea]
        for i in range(14):
            for j in range(5):
                x, y, c, e = i * 100, j * 104, rnd.choice(C), rnd.choice(C); a.rect(x, y, x + 101, y + 105, c); k = rnd.randint(0, 3)
                if k == 0: a.oval(x + 50, y + 52, 40, None, e)
                elif k == 1: a.poly([(x, y), (x + 100, y), (x, y + 104)], e)
                elif k == 2: a.d.pieslice((*a.p(x - 100, y), *a.p(x + 100, y + 208)), 270, 360, fill=rgb(e))
                else: [a.rect(x, y + 13 + 26 * q, x + 101, y + 26 + 26 * q, e) for q in range(4)]
    board('mural_shapes', 1400, 520, W, shapes, 0.7, 9)
    def cat(a): a.grad(0, 0, 900, 620, 0x2b2f6b, 0x7a4b8f); [a.oval(60 + 137 * i % 880, 40 + 71 * i % 300, 3 + i % 3, None, 0xfff1b8) for i in range(40)]; a.oval(700, 150, 90, None, 0xfff1b8); a.poly([(250, 620), (250, 330), (300, 190), (370, 270), (470, 270), (540, 190), (590, 330), (590, 620)], K); [(a.oval(x, 370, 46, 38, 0xc6f24a), a.oval(x, 370, 11, 34, K)) for x in (345, 495)]; a.poly([(402, 430), (438, 430), (420, 452)], 0xf28482); [a.line([(420 + s * 30, 446 + 8 * k), (420 + s * 190, 426 + 26 * k)], 0xb8b8c8, 4) for s in (-1, 1) for k in (0, 1, 2)]; a.text('FEED ME', 420, 556, 76, W, 320)
    board('mural_cat', 900, 620, 0x2b2f6b, cat, 0.8, 11)
    # flyers on poles and walls
    def lost(a): a.text('LOST', 200, 60, 96, R); a.rect(60, 116, 340, 356, 0xcfe0ee); a.poly([(130, 340), (130, 210), (156, 150), (184, 196), (216, 196), (244, 150), (270, 210), (270, 340)], 0xe08a3a); [a.oval(x, 238, 13, None, K) for x in (172, 228)]; a.text('ANSWERS TO "RENT"', 200, 394, 34, K, 350); a.text('NEVER WHEN DUE', 200, 436, 34, K, 350); [(a.line([(i * 50, 470), (i * 50, 540)], 0x999999, 2), a.text('555-0142', i * 50 + 25, 505, 11, K)) for i in range(8)]
    board('fly_cat', 400, 540, W, lost, 0.6, 2)
    def sale(a): a.text('YARD SALE', 300, 70, 100, R, 540); a.text('SATURDAY 8 AM', 300, 160, 56, K, 500); a.text('EVERYTHING MUST GO', 300, 226, 44, K, 500); a.text('(EXCEPT GRANDPA)', 300, 278, 40, R, 440); a.poly([(150, 320), (400, 320), (400, 304), (470, 340), (400, 376), (400, 360), (150, 360)], R)
    board('fly_sale', 600, 400, 0xffe94a, sale, 0.5, 4)
    def coach(a): a.rect(0, 0, 400, 540, 0xffc21a); a.text('GET BIG', 200, 66, 90, K, 360); bust(a, 200, 230, 66, 0xe03a2f, **BRUTUS); a.rect(0, 400, 400, 540, K); a.text('OR GET MEDIUM', 200, 440, 44, W, 350); a.text('IRON BLOCK GYM', 200, 496, 38, 0xffc21a, 340)
    board('fly_gym', 400, 540, 0xffc21a, coach, 0.4, 6)
    def band(a): a.rect(0, 0, 400, 540, 0x2b1b3d); a.rays(200, 250, 420, 0x4a2a6b, 16); a.text('LIVE!', 200, 60, 90, 0xff70d0); a.rect(90, 150, 310, 330, K, 14); [a.oval(x, 240, 46, None, 0x55565c, 0x999999, 5) for x in (145, 255)]; a.text('THE LATE PAYMENTS', 200, 380, 50, W, 370); a.text('SPIN RECORDS - FRIDAY', 200, 440, 32, 0xffd23f, 350); a.text('BRING YOUR OWN CHAIR', 200, 488, 26, W, 320)
    board('fly_band', 400, 540, 0x2b1b3d, band, 0.4, 8)
    # billboards
    def bb1(a): a.grad(0, 0, 1400, 480, 0xff9a3d, 0xffd84a); a.rays(1060, 240, 900, 0xffb04a, 20); [a.rect(860 + 46 * i, 330 - 46 * i, 1300 - 46 * i, 376 - 46 * i, (0xc8502f, 0xe07a4a)[i % 2], 4) for i in range(5)]; a.text('BRICKS!', 380, 150, 220, 0x8a2a1a, 700); a.text('BECAUSE STRAW DID NOT WORK', 380, 306, 50, 0x3a1a10, 700); a.text('PIG & SONS SUPPLY', 380, 400, 56, W, 600, out=0x8a2a1a, ow=5)
    board('bill_bricks', 1400, 480, 0xff9a3d, bb1, 0.5, 1)
    def bb2(a): a.rect(0, 0, 1400, 480, 0x173a63); a.text('YOUR AD HERE', 700, 170, 170, W, 1240); a.text('PLEASE. IT HAS BEEN YEARS.', 700, 320, 78, 0xffd23f, 1100); a.text('555-0177', 700, 420, 56, 0x9fd0ff)
    board('bill_empty', 1400, 480, 0x173a63, bb2, 0.8, 2)
    # film posters of the cinema: all invented here
    def f1(a): a.grad(0, 0, 600, 900, 0xff6a1a, 0x3a0a14); a.rays(300, 430, 900, 0xff8a2a, 22); bust(a, 300, 360, 110, 0x2f3b2a, skin=0xd99a6a, hair=0x1a1410, band=0xd22c2c, mood='flat', brow=0.12); a.rect(0, 640, 600, 900, 0x120608); a.text('MAX', 130, 716, 100, 0xffc21a, 200); a.text('KNUCKLE', 412, 716, 82, W, 300); a.text('LUNCH BREAK OF JUSTICE', 300, 800, 44, 0xff8a2a, 540); a.text('HE HAS 45 MINUTES.', 300, 856, 32, W, 460)
    def f2(a): a.grad(0, 0, 600, 900, 0x0a2a1a, 0x5aa03a); a.oval(300, 470, 230, 270, 0x7a3fa0); [a.oval(300 + 100 * k, 380, 62, None, W) for k in (-1, 0, 1)]; [a.oval(300 + 100 * k + 8, 388, 24, None, K) for k in (-1, 0, 1)]; a.d.chord((*a.p(150, 440), *a.p(450, 660)), 0, 180, fill=(60, 10, 40)); [a.poly([(180 + 40 * i, 552), (204 + 40 * i, 552), (192 + 40 * i, 588)], W) for i in range(6)]; a.text('GLORP', 300, 110, 170, 0xc6f24a, 520, out=0x0a1a10, ow=8); a.text('ATE MY HOMEWORK', 300, 780, 58, W, 540); a.text('AND THE DESK. AND THE TEACHER.', 300, 846, 28, 0xc6f24a, 520)
    def f3(a): a.grad(0, 0, 600, 900, 0x10204a, 0x7ac8e8); a.poly([(300, 300), (60, 900), (540, 900)], 0xbfe6f5); bust(a, 300, 330, 96, 0xf4f1ea, skin=0xf0cdb0, hair=0xe8e8ee, glasses=True); [a.line([(300 + 130 * s, 300), (300 + 190 * s, 240), (300 + 180 * s, 300), (300 + 250 * s, 220)], 0xffe600, 9) for s in (-1, 1)]; a.text('PROFESSOR', 300, 84, 90, W, 540); a.text('OOPS', 300, 170, 120, 0xffe600); a.rect(0, 720, 600, 900, 0x10204a); a.text('AND THE BUTTON', 300, 780, 60, W, 520); a.text('HE WAS TOLD.', 300, 850, 36, 0xffe600)
    def f4(a): a.grad(0, 0, 600, 900, 0xf7a6c1, 0xfff0d8); a.rect(180, 380, 420, 700, 0xb8743a, 20); a.oval(300, 380, 190, 120, 0xe8b06a); a.oval(300, 360, 170, 96, 0xf3c98a); [a.oval(240 + 120 * k, 500, 20, 28, K) for k in (0, 1)]; a.arc(300, 540, 60, 44, 20, 160, K, 9); a.text('LOVE', 300, 90, 150, 0xc8202a); a.text('& GLUTEN', 300, 210, 100, 0x8a3a5a, 520); a.text('A STORY WITH A LOT OF CRUST', 300, 800, 34, 0x8a3a5a, 520)
    for i, f in enumerate((f1, f2, f3, f4)): board('film%d' % (i + 1), 600, 900, W, f, 0, i)
    # theatre bills
    def t1(a): a.rect(0, 0, 500, 900, 0x7a1220); a.rect(22, 22, 478, 878, None, 0, 0xe3b64a, 6); a.text('TO PAY', 250, 150, 110, 0xf6e2a8, 420); a.text('OR NOT', 250, 260, 110, 0xf6e2a8, 420); a.text('TO PAY', 250, 370, 110, 0xf6e2a8, 420); a.rect(190, 470, 310, 640, 0xf0e6d4, 40); [a.oval(250 + 26 * s, 540, 13, 17, 0x7a1220) for s in (-1, 1)]; a.text('A TRAGEDY IN RENT', 250, 730, 38, 0xe3b64a, 420); a.text('BY THE LANDLORD', 250, 790, 34, W, 400)
    def t2(a): a.rect(0, 0, 500, 900, 0x17315a); a.rect(22, 22, 478, 878, None, 0, 0xe3b64a, 6); a.text('THE', 250, 110, 60, W); a.text('SWAN', 250, 200, 130, 0xf6e2a8, 420); a.text('LIFTS', 250, 320, 130, 0xf6e2a8, 420); barbell(a, 250, 480, 170, 0xe3b64a); a.oval(250, 600, 90, 54, W); a.line([(310, 590), (340, 520), (320, 480)], W, 20); a.text('A BALLET WITH WEIGHTS', 250, 740, 34, W, 420); a.text('TWO NIGHTS ONLY', 250, 800, 38, 0xe3b64a, 400)
    def t3(a): a.rect(0, 0, 500, 900, 0x1f4d42); a.rect(22, 22, 478, 878, None, 0, 0xe3b64a, 6); a.text('OPEN', 250, 150, 130, 0xf6e2a8, 420); a.text('MIC', 250, 280, 150, 0xf6e2a8, 420); a.oval(250, 470, 64, 80, 0xb6bdc3); a.rect(226, 540, 274, 690, K, 10); a.text('BE BRAVE.', 250, 750, 46, W, 420); a.text('OR SIT IN FRONT.', 250, 806, 34, 0xe3b64a, 400)
    for i, f in enumerate((t1, t2, t3)): board('bill%d' % (i + 1), 500, 900, W, f, 0, i)
    # mall and bakery
    def m1(a): a.grad(0, 0, 600, 1500, 0xff4f8b, 0xffb03a); a.text('MEGA', 300, 260, 190, W, 540); a.text('SALE', 300, 440, 210, W, 540); a.oval(300, 780, 210, None, 0xffe600); a.text('3%', 300, 790, 210, 0xc8202a, 330); a.text('OFF SOME THINGS', 300, 1120, 62, W, 540); a.text('MAYBE', 300, 1220, 80, 0x7a1240)
    def m2(a): a.grad(0, 0, 600, 1500, 0x2ec4b6, 0x1a5fb4); a.text('FOOD', 300, 240, 190, W, 540); a.text('COURT', 300, 420, 170, W, 540); pizza(a, 300, 760, 210, missing=2); a.text('YOU BE THE JUDGE', 300, 1130, 60, 0xffe600, 540); a.text('LEVEL 2', 300, 1240, 80, W)
    def m3(a): a.grad(0, 0, 600, 1500, 0x6a4c93, 0xff7f51); a.text('NEW', 300, 240, 220, 0xffe600); a.text('SHOES', 300, 430, 170, W, 540); a.poly([(120, 860), (120, 690), (230, 690), (300, 770), (470, 800), (490, 860)], W); a.rect(110, 860, 496, 896, 0xe63946, 12); a.text('SAME FEET', 300, 1140, 88, W, 520)
    for i, f in enumerate((m1, m2, m3)): board('mall%d' % (i + 1), 600, 1500, W, f, 0, i)
    def tick(a): a.rect(8, 8, 392, 292, None, 14, 0xc8202a, 7); a.text('TICKETS', 200, 60, 70, 0xc8202a, 340); prices(a, 40, 130, 320, (('HUMAN', '9'), ('KID', '6'), ('BRUTUS', '18')), 38, K, 0xc8202a, 52)
    board('fair_prices', 400, 300, 0xfff4d8, tick)
    def game(t, s, c, c2):
        def f(a): a.rays(400, 120, 700, c2, 26); a.rect(8, 8, 792, 232, None, 20, W, 8); a.text(t, 400, 96, 116, W, 720, out=0x3a1020, ow=8); a.text(s, 400, 190, 44, 0xffe600, 700, out=0x3a1020, ow=5)
        return f
    for n, t, s, c, c2 in (('rings', 'RING TOSS', 'NOBODY HAS EVER WON', 0xd22c2c, 0xe8483a), ('shoot', 'QUACK SHOT', '3 CORKS - 1 DUCK - NO MERCY', 0x1f5fae, 0x2f76cc), ('strong', 'HIT IT!', 'WINNERS GET A SPONGE', 0x6a3fa0, 0x7f52b8), ('corn', 'POPCORN', 'FRESH-ISH', 0xe08a1a, 0xf2a030), ('candy', 'COTTON CANDY', '100% AIR, 200% SUGAR', 0xd8448a, 0xee6aa8), ('darts', 'POP IT!', 'PLEASE AIM AT THE BALLOONS', 0x1f8a6a, 0x2fa883), ('guess', 'WEIGH-IN', 'I GUESS. YOU CRY.', 0xb3541e, 0xcf6a2c)): board('fair_' + n, 800, 240, c, game(t, s, c, c2))


def cars():
    """Dashboards and number plates."""
    def cluster(a):
        a.rect(0, 0, 680, 230, 0x0b0d12)
        for x, mx, v, c, u in ((150, 160, 0.0, 0x4cc9f0, 'MPH'), (530, 8, 0.12, 0xffb703, 'RPM')):
            a.oval(x, 122, 98, None, 0x141821, 0x2b3344, 3)
            for i in range(41): t = math.radians(140 + 260 * i / 40); r0 = 80 if i % 5 else 70; a.line([(x + r0 * math.cos(t), 122 + r0 * math.sin(t)), (x + 90 * math.cos(t), 122 + 90 * math.sin(t))], c if i / 40 < 0.82 else 0xff3b30, 2 if i % 5 else 4)
            for i in range(0, 9, 2): t = math.radians(140 + 260 * i / 8); a.text(str(int(mx * i / 8)), x + 52 * math.cos(t), 122 + 52 * math.sin(t), 20, 0xffffff)
            t = math.radians(140 + 260 * v); a.line([(x, 122), (x + 74 * math.cos(t), 122 + 74 * math.sin(t))], 0xff3b30, 6); a.oval(x, 122, 12, None, 0xe8ebf2); a.text(u, x, 172, 18, 0x9aa6bd)
        a.rect(264, 30, 416, 200, 0x111622, 12); a.text('E', 282, 176, 20, 0xff3b30); a.text('F', 398, 176, 20, 0xffffff); a.rect(296, 170, 384, 182, 0x2b3344, 5); a.rect(296, 170, 306, 182, 0xff3b30, 5); a.text('ALMOST EMPTY', 340, 146, 17, 0xffb703, 138); a.text('72\u00b0F', 340, 58, 30, 0xffffff); a.text('ODO 199,998', 340, 100, 20, 0x9fe870, 138)
    board('dash_cluster', 680, 230, 0x0b0d12, cluster)
    def nav(a):
        a.rect(0, 0, 470, 300, 0xdfe7d6)
        for x in range(-40, 480, 92): a.line([(x, -10), (x + 34, 310)], 0xffffff, 15)
        for y in (46, 128, 214, 286): a.line([(-10, y + 8), (480, y - 14)], 0xffffff, 17)
        a.rect(300, 60, 372, 112, 0xa8d5a2, 8); a.poly([(0, 236), (120, 226), (130, 300), (0, 300)], 0x9fd0ea); P = [(66, 262), (124, 222), (120, 128), (214, 122), (236, 206), (330, 200)]; a.line(P, 0x1f6fff, 14); a.oval(66, 262, 13, None, 0xffffff); a.oval(66, 262, 9, None, 0x1f6fff)
        a.oval(330, 184, 17, None, 0xe63946); a.poly([(315, 192), (345, 192), (330, 214)], 0xe63946); a.oval(330, 184, 7, None, 0xffffff); a.rect(12, 10, 300, 62, 0x14532d, 10); a.poly([(30, 46), (30, 32), (52, 32), (52, 22), (72, 37), (52, 52), (52, 42), (40, 42), (40, 46)], 0xffffff); a.text("TONY'S PIZZA  0.4 MI", 90, 36, 21, 0xffffff, 200, 'l')
        a.rect(384, 10, 458, 62, 0xffffff, 10); a.text('4', 421, 30, 26, 0x111111); a.text('MIN', 421, 50, 13, 0x555555); a.rect(0, 262, 470, 300, 0x10131a); a.text('NOW PLAYING: GYM ANTHEM 9 (AGAIN)', 235, 281, 16, 0xffffff, 440)
    board('dash_map', 470, 300, 0xdfe7d6, nav)
    for i, t in enumerate(('GYM 4EVR', 'NO CASH', 'PZA 1984', 'BIX OWES', 'RUN 2LAT', 'MMM PZA', 'SQT 500', 'BRK 0220', 'IM L8', 'OLD N SLO', 'NOT MINE', 'LFT HVY')):
        top, c = ((0x1f4e8c, 0x14305c), (0xb3201f, 0x14305c), (0x1b8a4b, 0x23303a))[i % 3]
        def plate(a, t=t, top=top, c=c, i=i): a.rect(4, 4, 536, 196, 0xf5f3e7, 18, c, 6); a.rect(8, 8, 532, 50, top, 14); a.rect(8, 34, 532, 50, top); a.text('BRICKVILLE', 270, 29, 30, 0xffffff); a.text(t, 270, 112, 96, c, 470); a.text('THE BLOCKY STATE', 270, 176, 20, c); [a.oval(x, 26, 7, None, 0x8a8f98) for x in (60, 480)]
        board(f'plate_{i}', 540, 200, 0xf5f3e7, plate, 0.3, i + 1)


def main():
    from . import art2; art2.main(); cars(); atlas(); tonys(); market(); gym(); home(); streets(); print(len(os.listdir(OUT)), 'pictures in', OUT)


if __name__ == '__main__': main()
