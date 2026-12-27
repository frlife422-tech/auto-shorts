"""Printed matter and games of the arcade. python3 -m city.art6
Every game is our own: sixteen frames of 160 x 120 pixels in one 4 x 4 sheet (arc_g0.png …), played by moving the picture on its screen."""
import math, random, os
from PIL import Image, ImageDraw, ImageFont
from .art import *
from .art import A, rgb, board, bust, slice_, BIX, BRUTUS, TONY, VO
import city.art as ART_
from .art4 import glorp
W, K = 0xffffff, 0x0b0b14
F0 = ImageFont.load_default_imagefont()
GAMES = ['BURGER BLASTER', 'PIZZA RUN', 'RENT RUNNER', 'CAT TOWER', 'GLORP ATTACKS', 'SOCK QUEST', 'TRAFFIC JAM 88', 'GRANNY TURBO', 'DRY PAINT', 'FISH OR BOOT', 'DOUGH FU', 'GYM KONG-ISH']
GAMES[11] = 'STAIRS OF PAIN'
COLS = [0xff5a3a, 0xffc72e, 0x3dd6ff, 0xff70c8, 0x9a5cff, 0x5aff9a, 0xff8a2a, 0xff4a8a, 0xd8d0b8, 0x2a9aff, 0xffe08a, 0xff4040]
P = dict(bix=(0xd9a27c, 0x3b2417, 0xffa02a), bru=(0xdfa06a, 0xffd23a, 0xe03a2f), vo=(0xf0cdb0, 0xf0f0f4, 0x9a4cd0), tony=(0xe9b78f, 0xffffff, 0x2f9a4a), cat=(0xff9a3a, 0xc86a1a, 0xffe0b0))


class G:
    """One tiny frame."""
    def __init__(s, bg): s.im = Image.new('RGB', (160, 120), rgb(bg)); s.d = ImageDraw.Draw(s.im)
    def r(s, x, y, w, h, c): s.d.rectangle((int(x), int(y), int(x + w - 1), int(y + h - 1)), fill=rgb(c))
    def o(s, x, y, r, c): s.d.ellipse((int(x - r), int(y - r), int(x + r), int(y + r)), fill=rgb(c))
    def l(s, x0, y0, x1, y1, c, w=1): s.d.line((int(x0), int(y0), int(x1), int(y1)), fill=rgb(c), width=w)
    def poly(s, q, c): s.d.polygon([(int(x), int(y)) for x, y in q], fill=rgb(c))
    def t(s, t, x, y, c, k=1, al='c'):
        w = int(F0.getlength(t)); m = Image.new('1', (w + 2, 12)); ImageDraw.Draw(m).text((1, 0), t, font=F0, fill=1); m = m.resize((m.width * k, m.height * k), 0); X = int(x - (m.width / 2 if al == 'c' else 0)); s.im.paste(Image.new('RGB', m.size, rgb(0x000000)), (X + 1, int(y) + 1), m) if sum(rgb(c)) > 330 else None; s.im.paste(Image.new('RGB', m.size, rgb(c)), (X, int(y)), m)
    def man(s, x, y, who, leg=0, big=1, arm=0):
        """12 x 18 blocky hero, feet at y."""
        sk, hr, sh = P[who]; q = big; s.r(x - 4 * q, y - 17 * q, 8 * q, 7 * q, sk); s.r(x - 4 * q, y - 18 * q, 8 * q, 3 * q, hr); s.r(x - 2 * q, y - 14 * q, q, 2 * q, K); s.r(x + 2 * q, y - 14 * q, q, 2 * q, K); s.r(x - 5 * q, y - 10 * q, 10 * q, 6 * q, sh)
        s.r(x - 7 * q, y - (10 + 3 * arm) * q, 2 * q, 5 * q, sk); s.r(x + 5 * q, y - (10 + 3 * arm) * q, 2 * q, 5 * q, sk); s.r(x - (4 + leg) * q, y - 4 * q, 3 * q, 4 * q, 0x2a3a6a); s.r(x + (1 + leg) * q, y - 4 * q, 3 * q, 4 * q, 0x2a3a6a)


def burger(g, x, y): g.r(x - 6, y - 5, 12, 3, 0xe0963a); g.r(x - 5, y - 6, 10, 1, 0xe0963a); g.r(x - 7, y - 2, 14, 1, 0x5ac83a); g.r(x - 6, y - 1, 12, 3, 0x7a3a1a); g.r(x - 6, y + 2, 12, 2, 0xe0963a); g.r(x - 3, y - 4, 1, 1, W); g.r(x + 2, y - 4, 1, 1, W)


def g0(g, i):
    rn = random.Random(1); [g.r(rn.randrange(160), (rn.randrange(120) + i * 4) % 120, 1, 1, 0x8a90c0) for _ in range(40)]; dx = (0, 3, 6, 9, 12, 9, 6, 3)[i % 8]
    [burger(g, 28 + 22 * c + dx, 30 + 16 * r) for r in range(3) for c in range(5) if not ((r, c) == (2, 3) and i > 7) and not ((r, c) == (1, 1) and i > 13)]
    if 8 <= i < 11: [g.r(94 + dx + rn.randrange(-9, 9), 62 + rn.randrange(-8, 8), 2, 2, (0xffe03a, 0xff5a3a)[q % 2]) for q in range(18)]
    x = 60 + 5 * i if i < 8 else 100 - 5 * (i - 8); g.r(x - 8, 106, 16, 5, 0xd8dce8); g.r(x - 2, 100, 4, 6, 0xffd23a); g.r(x - 1, 96 - (i * 9) % 40, 2, 6, 0xff4a4a); g.t('SCORE %04d' % (120 + 40 * (i // 4)), 42, 2, 0xffe03a); g.t('HUNGRY!', 130, 2, W)


def g1(g, i):
    g.r(0, 0, 160, 80, 0x5ac8ff); [g.r((30 + 60 * q - i * 2) % 190 - 20, 18 + 8 * (q % 2), 22, 6, W) for q in range(3)]; [g.r((40 * q - i * 5) % 200 - 30, 50 - 10 * (q % 3), 26, 40, (0xd86a4a, 0xe8b45a, 0x8ab4d8)[q % 3]) for q in range(5)]; g.r(0, 88, 160, 32, 0x7a7f90); [g.r((26 * q - i * 13) % 182 - 20, 102, 13, 3, W) for q in range(7)]
    y = 92 - 26 * math.sin(math.pi * min(1, max(0, (i - 4) / 7))); g.man(46, y, 'bix', (-2, 0, 2, 0)[i % 4], arm=1); g.r(40, y - 22, 14, 3, 0xe8c79a); X = 150 - 13 * i + (208 if 150 - 13 * i < -20 else 0); g.r(X, 80, 10, 12, 0xff8a2a); g.r(X, 84, 10, 2, W); [g.poly([((90 + 40 * q - i * 13) % 208 - 20, 58), ((100 + 40 * q - i * 13) % 208 - 20, 58), ((95 + 40 * q - i * 13) % 208 - 20, 68)], 0xffd23a) for q in range(2)]; g.t('30 MIN OR FREE', 80, 3, W); g.t('LATE: %d MIN' % (41 + i // 5), 80, 108, 0xffe03a)


def g2(g, i):
    B = 0xa85a3a; g.r(0, 0, 160, 120, 0x2a2436); [g.r(8 + 12 * q, 18 + 12 * p, 6, 6, 0x322b40) for q in range(12) for p in range(8)]; [g.r(x, y, w, h, B) for x, y, w, h in ((4, 14, 152, 3), (4, 112, 152, 3), (4, 14, 3, 100), (153, 14, 3, 100), (24, 32, 46, 12), (90, 32, 46, 12), (24, 60, 20, 34), (62, 60, 36, 12), (62, 84, 36, 12), (116, 60, 20, 34))]; path = [(14, 24)] + [(14 + 16.2 * q, 24) for q in range(1, 5)] + [(79, 24 + 10 * q) for q in range(1, 4)] + [(79 + 10 * q, 53) for q in range(1, 4)] + [(109, 53 + 10 * q) for q in range(1, 6)]
    [g.r(x + 2, y + 2, w - 4, 1, 0xc87a54) for x, y, w, h in ((24, 32, 46, 12), (90, 32, 46, 12), (62, 60, 36, 12), (62, 84, 36, 12))]; coin = lambda x, y: (g.r(x - 2, y - 1, 5, 5, 0xffd23a), g.r(x, y, 1, 3, 0x8a5a0a)); [coin(x, y) for j, (x, y) in enumerate(path) if j > i and j % 2]; [coin(16 + 18 * q, 103) for q in range(8)]; x, y = path[i % 16]; xx, yy = path[max(0, i - 3)]; g.man(xx, yy + 9, 'vo', (-1, 1)[i % 2], arm=1); g.man(x, y + 9, 'bix', (-1, 1)[i % 2]); g.t('RENT DUE: $900', 58, 1, 0xff70c8); g.t('CASH $%d' % (i // 4), 134, 1, 0x5aff8a)


def cat(g, x, y, c=0): m = (0xff9a3a, 0xb8b8c8, 0x4a4a5a, 0xf4e4c4)[c % 4]; g.r(x - 9, y - 9, 18, 9, m); g.r(x + 4, y - 14, 9, 8, m); g.poly([(x + 4, y - 14), (x + 4, y - 18), (x + 7, y - 14)], m); g.poly([(x + 12, y - 14), (x + 12, y - 18), (x + 9, y - 14)], m); g.r(x + 6, y - 11, 1, 2, K); g.r(x + 10, y - 11, 1, 2, K); g.r(x - 13, y - 14, 3, 10, m)


def g3(g, i):
    g.r(0, 0, 160, 120, 0x3a2a5a); g.r(0, 104, 160, 16, 0x6a4a8a); s = math.sin(i * math.pi / 8) * 1.2; [cat(g, 78 + (-1) ** q * 3 + s * q, 104 - 9 * q, q) for q in range(6)]; y = 8 + i * 3.4; cat(g, 78 + 12 * math.sin(i * .5), min(y, 50), 6 + i // 12); g.t('CATS: %d' % (6 + (i > 12)), 28, 3, W); g.t('BALANCE?', 128, 3, 0xffe03a); i > 12 and g.t('MEOW', 122, 44, 0xff70c8)


def g4(g, i):
    g.r(0, 0, 160, 120, 0x1a0a3a); rn = random.Random(4); [g.r(rn.randrange(160), rn.randrange(70), 1, 1, W) for _ in range(30)]; [g.r(16 * q, 84 - 7 * ((q * 5) % 6), 14, 60, 0x3a2a6a) for q in range(10)]; [g.r(16 * q + 3 + 5 * (e % 2), 88 - 7 * ((q * 5) % 6) + 8 * (e // 2), 2, 3, 0xffd23a) for q in range(10) for e in range(6) if (q + e + i // 4) % 3]
    x, y = 80 + 14 * math.sin(i * math.pi / 8), 48 + 3 * math.cos(i * math.pi / 4); g.o(x, y, 24, 0x9a4cff); [(g.o(x + 13 * q, y - 6, 5, W), g.o(x + 13 * q + 2 * math.sin(i * math.pi / 8), y - 5, 2, K)) for q in (-1, 0, 1)]; h = 4 + (i % 4) * 2; g.r(x - 13, y + 6, 26, h, K); [g.poly([(x - 13 + 5 * q, y + 6), (x - 9 + 5 * q, y + 6), (x - 11 + 5 * q, y + 10)], W) for q in range(5)]; i % 4 > 1 and g.t('SNACK!', x + 40, y - 26, 0xffe03a); g.r(20 + 8 * i, 104, 14, 6, 0xff4a4a); g.t('BLOCKS EATEN %d' % (3 + i // 5), 80, 1, 0x5aff9a)


def g5(g, i):
    g.r(0, 0, 160, 120, 0x2f8a4a); rn = random.Random(5); [g.r(rn.randrange(160), rn.randrange(80), 3, 2, 0x4aaa5a) for _ in range(40)]; g.r(70, 0, 22, 82, 0xd8b878); g.r(104, 18, 34, 28, 0xa85a3a); g.r(100, 12, 42, 8, 0x5a2a4a); g.r(116, 32, 10, 14, 0x3a1a10); g.man(80, 62 + (i % 4 > 1), 'bix', 0); g.r(40, 44, 6, 14, W); g.r(40, 56, 12, 5, W); g.r(40, 46, 6, 2, 0xff4a4a); i % 4 < 2 and g.t('!', 48, 28, 0xffe03a, 2); g.r(4, 84, 152, 33, 0x10183a); g.r(6, 86, 148, 29, 0x2a3a7a); t = 'YOU FOUND A SOCK. IT IS NOT YOURS.'; n = min(len(t), 3 * (i + 1)); g.t(t[:18][:n], 12, 88, W, al='l'); n > 18 and g.t(t[18:n], 12, 101, W, al='l')


def car(g, x, y, c): g.r(x - 6, y - 10, 12, 20, c); g.r(x - 5, y - 5, 10, 4, 0x9ad8ff); g.r(x - 5, y + 4, 10, 3, 0x9ad8ff); [g.r(x + q, y + p, 2, 5, K) for q in (-8, 6) for p in (-8, 4)]


def g6(g, i):
    g.r(0, 0, 160, 120, 0x3a8a3a); g.r(30, 0, 100, 120, 0x5a5e6a); [g.r(62 + 33 * q, 6 + 24 * p, 2, 12, W) for q in (0, 1) for p in range(5)]; [car(g, 46 + 33 * c, 16 + 28 * r, (0xe03a3a, 0x3a7ae0, 0xffc72e, 0xf0f0f0, 0x9a4cd0, 0x3ab86a)[(r * 3 + c) % 6]) for r in range(4) for c in range(3)]; i % 4 < 2 and g.t('HONK', 46 + 33 * (i // 4 % 3), 34 + 22 * (i // 8), 0xffe03a); g.t('0 MPH', 80, 107, 0x5aff8a); g.t('TIME', 14, 4, W); g.t('%d:%02d' % (3, 10 + i), 14, 16, 0xffe03a); g.t('LAP', 146, 4, W); g.t('0', 146, 16, 0xffe03a)


def g7(g, i):
    g.r(0, 0, 160, 50, 0xff8a5a); g.o(80, 48, 18, 0xffe08a); [g.poly([(20 * q - 10, 50), (20 * q + 8, 34 - 5 * (q % 2)), (20 * q + 26, 50)], 0x8a3a7a) for q in range(9)]; c = 14 * math.sin(i * math.pi / 8)
    for y in range(50, 120, 2): f = (y - 48) / 72; z = 1 / f; b = int(z * 5 + i * 1.0) % 2; X = 80 + c * (1 - f) ** 2 * 3; w = 8 + 74 * f; g.r(0, y, 160, 2, (0x3a9a4a, 0x2f8a40)[b]); g.r(X - w, y, 2 * w, 2, (W, 0xe03a3a)[b]); g.r(X - w * .88, y, 2 * w * .88, 2, 0x55586a); b and g.r(X - w * .03, y, max(1, w * .06), 2, W)
    x = 80 - c * .8; g.r(x - 15, 100, 30, 12, 0xb04ad0); g.r(x - 17, 104, 6, 12, K); g.r(x + 11, 104, 6, 12, K); g.r(x - 6, 88, 12, 12, 0xff70c8); g.o(x, 84, 6, 0xf0f0f4); g.r(x - 10, 112, 20, 3, 0xffd23a); i % 2 and g.r(x - 12, 116, 4, 3, 0xffa02a); g.t('GRANNY 1ST', 38, 2, W); g.t('%d MPH' % (188 + i), 130, 2, 0xffe03a)


def g8(g, i):
    g.r(0, 0, 160, 120, 0xb8d0c0); g.r(20, 16, 120, 76, 0xe8d8b0); g.r(20, 16, 120, 3, 0xa88a5a); g.r(20, 89, 120, 3, 0xa88a5a); g.r(20, 16, 3, 76, 0xa88a5a); g.r(137, 16, 3, 76, 0xa88a5a); [g.r(30 + 12 * q, 20, 10, 40 + 6 * ((q * 3) % 5), 0xe6c050) for q in range(9)]; g.r(60, 60, 3, 4 + i // 4, 0xe6c050); g.t('DRYING... %d%%' % (12 + (i > 14)), 80, 94, 0x3a3a3a); g.t('LEVEL 1 OF 900', 80, 2, 0x3a3a3a); g.t('PRESS ANY KEY TO WAIT' if i % 8 < 5 else ' ', 80, 107, 0xb03a2a)


def g9(g, i):
    g.r(0, 0, 160, 50, 0x8ad8ff); g.r(0, 50, 160, 70, 0x2a6ad0); [g.r((20 * q + i * 2) % 170 - 8, 52 + 10 * (q % 4), 10, 1, 0x7ab0ff) for q in range(14)]; b = math.sin(i * math.pi / 8) * 2; g.poly([(38, 46 + b), (92, 46 + b), (84, 57 + b), (46, 57 + b)], 0xa85a2a); g.man(62, 47 + b, 'bru', 0, arm=1); g.l(70, 34 + b, 104, 22 + b, 0x5a3a1a, 2); y = 92 - 5 * max(0, i - 6); g.l(104, 22 + b, 104, y, W)
    g.r(99, y, 6, 12, 0x5a3a2a); g.r(99, y + 9, 12, 5, 0x5a3a2a); [(g.poly([(X, Y), (X + 12, Y - 5), (X + 12, Y + 5)], c), g.poly([(X + 11, Y), (X + 17, Y - 5), (X + 17, Y + 5)], c)) for X, Y, c in (((150 - i * 7) % 180 - 16, 84, 0xffa02a), ((90 - i * 5) % 180 - 16, 106, 0xff70c8))]; g.t('BOOTS 14  FISH 0', 80, 2, 0x10204a); i > 11 and g.t('BOOT!', 130, 58, 0xffe03a)


def g10(g, i):
    g.r(0, 0, 160, 120, 0x8a2a2a); g.r(0, 88, 160, 32, 0xd8a86a); [g.r(8 + 38 * q, 20, 26, 40, 0x6a1a1a) for q in range(4)]; g.r(6, 8, 62, 6, K); g.r(92, 8, 62, 6, K); g.r(7, 9, 60 - i, 4, 0x5aff8a); g.r(93 + 2 * i, 9, 60 - 2 * i, 4, 0xffd23a); p = i % 8; g.man(50 + (6 if p in (3, 4) else 0), 100, 'tony', (-1, 1)[p % 2], 2, arm=1 if p < 3 else 0); sq = (0, 0, 0, 5, 7, 4, 2, 0)[p]; g.o(108 + sq, 86, 17, 0xf6e2b4); g.r(98 + sq, 80, 3, 4, K); g.r(108 + sq, 80, 3, 4, K); g.r(100 + sq, 90, 9, 2, K); p in (3, 4) and (g.r(66, 82, 26, 5, 0xe9b78f), g.t('POW', 88, 52, 0xffe03a, 2)); g.t('TONY', 22, 15, W); g.t('DOUGH', 134, 15, W); g.t('ROUND %d' % 7, 80, 104, 0x5a1a1a)


def g11(g, i):
    g.r(0, 0, 160, 120, 0x141830); [g.r(12 * q, 112 - 8 * q, 160, 8, (0xe05a3a, 0xc84a2a)[q % 2]) for q in range(12)]; k = i / 16; [(g.man(18 + 12 * (q + (k if q == 2 else 0)) + 4, 112 - 8 * (q + (k if q == 2 else 0)), 'bru', (-1, 1)[i % 2], arm=1)) for q in (2,)]; q = (i * .8) % 11; x = 150 - 12 * q; y = 112 - 8 * (12 - q) + 8; g.o(x, y - 6 - 5 * abs(math.sin(q * 3)), 6, 0xc8ccd8); g.o(x, y - 6 - 5 * abs(math.sin(q * 3)), 2, 0x5a5e6a); g.man(144, 22, 'vo', 0, arm=(i // 2) % 2); g.t('FLOOR 2 OF 99', 44, 2, 0xffe03a); g.t('NO ELEVATOR', 40, 14, 0xff70c8)


def sheets():
    for n in range(12):
        S = Image.new('RGB', (1280, 960))
        for i in range(16):
            g = G(K); globals()['g%d' % n](g, i); S.paste(g.im.resize((320, 240), 0), (320 * (i % 4), 240 * (i // 4)))
        S.save(os.path.join(ART_.OUT, 'arc_g%d.png' % n), optimize=True)


def prints():
    def mq(n):
        c = COLS[n]
        def f(a):
            a.rect(0, 0, 640, 170, tuple(int(v * .28) for v in rgb(c))); a.rays(320, 85, 700, tuple(int(v * .42) for v in rgb(c)), 22); a.text(GAMES[n], 320, 88, 104, W, 590, out=c, ow=9)
        return f
    [board(f'arc_m{n}', 640, 170, 0, mq(n)) for n in range(12)]
    def side(n):
        c = COLS[n]; D = tuple(int(v * .3) for v in rgb(c))
        def f(a): a.rect(0, 0, 400, 900, D); [a.poly([(0, 900 - 210 * q), (400, 700 - 210 * q), (400, 640 - 210 * q), (0, 840 - 210 * q)], c if q % 2 else W) for q in range(-1, 5)]; a.oval(200, 330, 138, None, D, W, 8); emblem(a, n, 200, 330)
        return f
    def emblem(a, n, x, y):
        who = {1: BIX, 2: VO, 6: BIX, 7: VO, 9: BRUTUS, 10: TONY, 11: BRUTUS}
        if n in who: bust(a, x, y + 4, 62, (0xffa02a, 0xe03a2f)[who[n] is BRUTUS], **{q: v for q, v in who[n].items() if q != 'shirt'})
        elif n == 4: glorp(a, x, y, 96)
        else: a.text({0: 'BURGER', 3: 'MEOW', 5: 'SOCK', 8: 'PAINT'}[n], x, y - 24, 62, W, 220); a.text({0: 'PEW PEW', 3: 'x 9', 5: '(LEFT)', 8: '(WET)'}[n], x, y + 36, 50, COLS[n], 200)
    [board(f'arc_s{n}', 400, 900, 0, side(n)) for n in range(12)]
    def carpet(a):
        rn = random.Random(3); a.rect(0, 0, 512, 512, 0x0d0a1e); C = (0xff3fa4, 0x35e8ff, 0xb6ff3a, 0xffd23a, 0x9a5cff)
        def wrap(f, x, y): [f(x + dx, y + dy) for dx in (-512, 0, 512) for dy in (-512, 0, 512)]
        for i in range(96):
            x, y, c, k, s, r = rn.uniform(0, 512), rn.uniform(0, 512), C[i % 5], i % 6, rn.uniform(11, 22), rn.uniform(0, 6.28); R = lambda u, v: (u * math.cos(r) - v * math.sin(r), u * math.sin(r) + v * math.cos(r))
            def f(X, Y):
                q = lambda u, v: (X + R(u * s, v * s)[0], Y + R(u * s, v * s)[1])
                if k == 0: a.line([q(-1.6 + .4 * j, .35 * (-1) ** j) for j in range(9)], c, 5)
                elif k == 1: a.oval(X, Y, s * .62, None, c); a.line([q(-1.1, .35), q(1.1, -.35)], C[(i + 2) % 5], 5)
                elif k == 2: a.poly([q(math.sin(j * math.pi / 5) * (1, .45)[j % 2], math.cos(j * math.pi / 5) * (1, .45)[j % 2]) for j in range(10)], c)
                elif k == 3: a.line([q(.9 * math.cos(j * .4), .9 * math.sin(j * .4)) for j in range(11)], c, 6)
                elif k == 4: a.line([q(-.8, -.6), q(.8, -.6), q(0, .8), q(-.8, -.6)], c, 5)
                else: [a.oval(*q(.9 * math.cos(j * 2.1), .9 * math.sin(j * 2.1)), 4, None, c) for j in range(3)]
            wrap(f, x, y)
    board('arc_carpet', 512, 512, 0, carpet)
    def sheet(c, f, title, lines, size=52):
        def g(a): a.rect(0, 0, 700, 1000, c); a.rect(24, 24, 676, 976, None, 0, f, 7); a.text(title, 350, 130, 120, f, 600); [a.text(t, 350, 270 + i * (640 / max(1, len(lines))), size, W, 610) for i, t in enumerate(lines)]
        return g
    board('arc_rules', 700, 1000, 0, sheet(0x1c1440, 0x35e8ff, 'HOUSE RULES', ('NO KICKING THE GAMES', 'NO CRYING ON THE GAMES', 'NO LIFTING THE GAMES', '(BRUTUS)', 'BIX: THAT IS NOT A TOKEN', 'HAVE FUN. THAT IS AN ORDER.')))
    def hi(a): a.rect(0, 0, 1000, 640, K); a.rect(14, 14, 986, 626, None, 0, 0x35e8ff, 8); a.text('HIGH SCORES', 500, 90, 100, 0xffd23a, 700); [(a.text(f'{i + 1}. {n}', 110, 200 + 76 * i, 62, c, al='l'), a.text(s, 890, 200 + 76 * i, 62, c, al='r')) for i, (n, s, c) in enumerate((('BIX', '999,999', 0xff70c8), ('BIX', '999,998', 0xff70c8), ('BIX', '999,997', 0xff70c8), ('GRANNY', '640,000', 0xb6ff3a), ('BRUTUS', '12', 0xff5a3a)))]; a.text('(BIX HAS THE KEY TO THE BOARD)', 500, 590, 36, W, 800)
    board('arc_high', 1000, 640, 0, hi)
    def prize(a): a.grad(0, 0, 1200, 560, 0x5a1a7a, 0x2a0f4a); a.text('PRIZES', 600, 80, 110, 0xffd23a, 700); [(a.text(t, 80, 190 + 66 * i, 54, W, al='l', fit=720), a.text(p, 1120, 190 + 66 * i, 54, 0x35e8ff, al='r')) for i, (t, p) in enumerate((('HALF AN ERASER', '900'), ('PENCIL (USED)', '2,500'), ('BALLOON, FLAT', '4,000'), ('SMALL BEAR', '60,000'), ('BIG BEAR', 'LOL')))]; a.text('PRICES IN TICKETS. WE DO NOT TAKE FEELINGS.', 600, 525, 34, 0xffc0e8, 1050)
    board('arc_prizes', 1200, 560, 0, prize)
    def tok(a): a.rect(0, 0, 600, 420, 0x101a3a); a.oval(300, 170, 118, None, 0xffc72e, 0xa8740a, 12); a.text('1', 300, 176, 170, 0x7a5206); a.text('$5 = 20 TOKENS', 300, 330, 58, W, 540); a.text('$5 = REGRET', 300, 384, 40, 0xff70c8, 540)
    board('arc_token', 600, 420, 0, tok)
    def mole(a): a.rect(0, 0, 900, 300, 0xffa02a); a.rays(450, 150, 900, 0xffb84a, 20); a.text('WHACK-A-BIX', 450, 118, 150, W, 820, out=0x7a2a10, ow=12); a.text('HE OWES YOU MONEY TOO', 450, 236, 54, 0x5a1a08, 760)
    board('arc_mole', 900, 300, 0, mole)
    def hoop(a): a.rect(0, 0, 640, 200, 0xd8401a); a.text('HOOP-ISH', 320, 88, 120, W, 580, out=0x5a1406, ow=8); a.text('RIM IS OVAL. LIKE LIFE.', 320, 168, 36, 0xffe08a, 560)
    board('arc_hoop', 640, 200, 0, hoop)
    def dance(k):
        def g(a):
            a.grad(0, 0, 960, 540, (0x3a0f5a, 0x0f3a5a)[k % 2], 0x0a0a1e); C = (0xff3fa4, 0x35e8ff, 0xb6ff3a, 0xffd23a)
            for c in range(4):
                x = 210 + 180 * c; a.oval(x, 84, 52, None, None, W, 6)
                for q in range(4):
                    y = 84 + ((q * 150 + c * 90 - k * 75) % 600)
                    if y > 40: s = 38; r = (90, 180, 0, 270)[c]; R = lambda u, v: (x + s * (u * math.cos(math.radians(r)) - v * math.sin(math.radians(r))), y + s * (u * math.sin(math.radians(r)) + v * math.cos(math.radians(r)))); a.poly([R(1, 0), R(0, 1), R(0, .45), R(-1, .45), R(-1, -.45), R(0, -.45), R(0, -1)], C[c])
            a.text(('PERFECT!', 'OOF', 'WOW-ISH', 'MY KNEE')[k % 4], 480, 470, 90, W, 700, out=0xff3fa4, ow=8)
        return g
    [board(f'arc_dance{k}', 960, 540, 0, dance(k)) for k in range(4)]
    def ooo(a): a.rect(0, 0, 420, 300, 0xfff8e0); a.text('OUT OF ORDER', 210, 80, 60, 0xd02a2a, 380); a.text('(BRUTUS "HELPED")', 210, 160, 38, 0x1a1a1a, 380); a.text('SORRY -B', 210, 230, 46, 0x2a4ad0, 300)
    board('arc_ooo', 420, 300, 0, ooo)
    def clawm(a): a.rect(0, 0, 700, 200, 0xff3fa4); a.text('GRAB-ISH', 350, 88, 130, W, 620, out=0x5a0f3a, ow=9); a.text('SO CLOSE EVERY TIME', 350, 168, 38, 0xffe08a, 600)
    board('arc_claw', 700, 200, 0, clawm)
    def pin(a): a.rect(0, 0, 560, 560, 0x10204a); a.rays(280, 300, 600, 0x1a3a7a, 18); a.text('TILT', 280, 120, 170, 0xffd23a, 500, out=0xd02a2a, ow=10); bust(a, 280, 330, 90, 0xe03a2f, **{q: v for q, v in BRUTUS.items() if q != 'shirt'}); a.text('IT WAS LIKE THAT', 280, 510, 50, W, 500)
    board('arc_pin', 560, 560, 0, pin)
    def field(a): a.rect(0, 0, 500, 900, 0x142a6a); [a.oval(x, y, r, None, c, W, 6) for x, y, r, c in ((150, 260, 56, 0xff3fa4), (350, 260, 56, 0x35e8ff), (250, 400, 56, 0xffd23a))]; [a.poly([(x, 620), (x + 40, 560), (x + 60, 620)], 0xb6ff3a) for x in (90, 220, 350)]; a.text('GYM BALL', 250, 120, 84, W, 440); a.text('LIFT', 250, 700, 74, 0xffd23a, 300); a.arc(250, 260, 210, 200, 180, 360, W, 7)
    board('arc_field', 500, 900, 0, field)


def main(): sheets(); prints()


if __name__ == '__main__': main()
