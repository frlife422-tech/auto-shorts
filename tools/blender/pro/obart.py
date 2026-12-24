"""Labels, prints and moving screens of the hand objects. python3 obart.py [names]: writes assets/generated/objects/*.png.
A screen is an atlas of COLS x ROWS frames; objects.screen_mat() steps through it with the frame number."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from city import art
from city.art import A, rgb, mixc
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../assets/generated/objects'); LABEL = {}; SCREEN = {}


def label(w, h, bg=0xffffff):
    def deco(f): LABEL[f.__name__] = (w, h, bg, f); return f
    return deco


def screen(w, h, cols, rows, step=3, bg=0x0b0d12):
    """step = render frames (at 30 fps) each picture stays on."""
    def deco(f): SCREEN[f.__name__] = (w, h, cols, rows, step, bg, f); return f
    return deco


S = lambda x: x * x * (3 - 2 * x)
cl = lambda x: max(0.0, min(1.0, x))
PH = 'happy'


# ------------------------------------------------------------------ prints
@label(600, 420, 0xc8102e)
def soda(a): a.grad(0, 0, 600, 420, 0xe3203b, 0x9d0b22); a.rect(0, 206, 600, 294, 0xffffff); [(a.text('BLOK', x, 130, 88, 0xffffff, out=0x6d0617, ow=5), a.text('COLA', x, 250, 62, 0xc8102e), a.text('NOW WITH SQUARE BUBBLES', x, 362, 17, 0xffd9de)) for x in (150, 450)]


@label(600, 360, 0x8ed1f0)
def water(a): a.grad(0, 0, 600, 360, 0xe9f8ff, 0x59b7e8); [(a.poly([(x - 110, 210), (x - 50, 110), (x - 10, 165), (x + 40, 80), (x + 110, 210)], 0x2a6fd0), a.poly([(x + 14, 125), (x + 40, 80), (x + 64, 122)], 0xffffff), a.text('MT. TAP', x, 260, 50, 0x123a72), a.text('LOCALLY SOURCED FROM A SINK', x, 312, 15, 0x123a72)) for x in (150, 450)]


@label(700, 300, 0xd62828)
def ketchup(a): [(a.rect(x - 150, 40, x + 150, 260, 0xfff4e3, 24), a.text('KETCH-UP', x, 105, 56, 0xb3201f, 270), a.text('OR AT LEAST TRY', x, 160, 22, 0x333333), a.oval(x, 215, 26, None, 0xd62828), a.rect(x - 4, 182, x + 4, 196, 0x2f8f3a)) for x in (175, 525)]


@label(600, 600, 0xf6f0e2)
def milk(a): a.rect(0, 0, 600, 200, 0x3a86c8); a.text('MOOLK', 300, 105, 120, 0xffffff, out=0x1c4f86, ow=6); a.oval(300, 360, 110, 95, 0xffffff, 0x222222, 5); a.oval(255, 330, 34, 42, 0x222222); a.oval(268, 330, 9, None, 0xffffff); a.oval(345, 330, 9, None, 0x222222); a.oval(300, 400, 62, 36, 0xf4a6b0); a.oval(278, 400, 8, None, 0x9c5560); a.oval(322, 400, 8, None, 0x9c5560); a.text('2% MILK, 98% ATTITUDE', 300, 520, 32, 0x1c4f86, 540)


@label(500, 700, 0xffb703)
def cereal(a): a.grad(0, 0, 500, 700, 0xffd23f, 0xff7b00); a.rays(250, 430, 520, 0xffe58a, 18); a.text('BLOCK-OS', 250, 110, 92, 0xffffff, 450, out=0xb3201f, ow=8); a.text('CRUNCHY CORNERS!', 250, 180, 32, 0x7a1a10); a.oval(250, 520, 190, 70, 0x2a6fd0); a.oval(250, 495, 180, 55, 0xffffff); [a.rect(120 + (i * 67) % 240, 455 + (i * 41) % 60, 154 + (i * 67) % 240, 489 + (i * 41) % 60, (0xe0a24a, 0xd98a2a, 0xc97a1c)[i % 3], 7, 0x9a5a12, 3) for i in range(14)]; a.text('NOT ACTUALLY FOOD ADVICE', 250, 662, 20, 0x7a1a10)


@label(500, 640, 0x7b2cbf)
def chips(a): a.grad(0, 0, 500, 640, 0x9d4edd, 0x3c096c); a.rays(250, 340, 420, 0x8a3ad0, 16); a.text('KRUNCH', 250, 130, 104, 0xffe600, 450, out=0x24003f, ow=8); a.text('90% AIR, 10% DRAMA', 250, 205, 28, 0xffffff); [a.oval(250 + 95 * math.cos(i * 1.3), 390 + 70 * math.sin(i * 1.3), 74, 50, 0xffc857, 0xd98a1a, 5) for i in range(5)]; a.oval(250, 390, 80, 54, 0xffd97a, 0xd98a1a, 5); a.text('PAPRIKA-ISH', 250, 560, 40, 0xffffff)


@label(800, 260, 0x5c2a12)
def choco(a): a.grad(0, 0, 800, 260, 0x7a3b1c, 0x3d1a0a); a.rect(0, 26, 800, 40, 0xe6b84c); a.rect(0, 220, 800, 234, 0xe6b84c); a.text('NUTTY BLOCK', 400, 118, 92, 0xffe3a8, 720, out=0x2a1006, ow=6); a.text('YOU WERE GOING TO SHARE IT ANYWAY', 400, 186, 24, 0xffffff)


@label(900, 400, 0x2f7d4f)
def bill(a):
    a.rect(0, 0, 900, 400, 0xcfe3c4); a.rect(16, 16, 884, 384, 0xdbeacb, 6, 0x2f7d4f, 8); a.rect(36, 36, 864, 364, 0xcfe3c4, 4, 0x2f7d4f, 3); [a.line([(40 + 11 * i, 40), (40 + 11 * i + 60, 360)], 0xbcd6ae, 1.5) for i in range(70)]
    a.oval(450, 200, 118, 142, 0xe6f1da, 0x2f7d4f, 6); a.rect(398, 130, 502, 240, 0x8fb98a, 10); a.rect(392, 112, 508, 146, 0x2f7d4f, 6); [a.oval(x, 185, 11, None, 0xffffff) for x in (428, 472)]; [a.oval(x, 187, 5, None, 0x1f4a30) for x in (428, 472)]; a.arc(450, 205, 26, 16, 20, 160, 0x1f4a30, 5); a.rect(380, 250, 520, 330, 0x5d9a6c, 14)
    [a.text('20', x, y, 74, 0x2f7d4f) for x, y in ((100, 88), (800, 88), (100, 316), (800, 316))]; a.text('BLOK', 250, 175, 46, 0x1f4a30); a.text('BUCKS', 250, 222, 46, 0x1f4a30); a.oval(690, 200, 48, None, None, 0x2f7d4f, 5); a.star(690, 200, 34, 0x2f7d4f)


@label(856, 540, 0x1d2b64)
def credit(a): a.grad(0, 0, 856, 540, 0x1f3c88, 0x0b132b); [a.arc(700, 60, 120 + 46 * i, 120 + 46 * i, 90, 200, 0x3f62bd, 3) for i in range(9)]; a.text('BLOK BANK', 60, 82, 52, 0xffffff, al='l'); a.rect(64, 170, 178, 262, 0xe6c15a, 14); [a.line([(64, 170 + 23 * i), (178, 170 + 23 * i)], 0xa8842c, 3) for i in (1, 2, 3)]; a.text('4000  1234  5678  9010', 60, 338, 56, 0xf2f4fa, 740, al='l'); a.text('MAXED OUT SINCE 09/21', 60, 406, 28, 0xb9c6ea, al='l'); a.text('BIX', 60, 474, 44, 0xffffff, al='l'); [a.rect(676 + 34 * i, 484 - 30 * i, 704 + 34 * i, 500, c, 5) for i, c in enumerate((0xf2f4fa, 0x8fd3ff, 0xffb703))]


@label(420, 1000, 0xfdfcf7)
def receipt(a): a.text("TONY'S PIZZA", 210, 60, 46, 0x222222); a.text('MAIN AVENUE 12', 210, 104, 22, 0x666666); a.line([(24, 134), (396, 134)], 0x999999, 2); art.prices(a, 24, 180, 372, (('MARGHERITA', '11.00'), ('THE BRUTUS', '24.00'), ('EXTRA CHEESE', '2.50'), ('EXTRA EXTRA', '2.50'), ('SECOND EXTRA', '2.50'), ('NAPKINS', '0.00'), ('SO MANY NAPKINS', '4.00'), ('REGRET', '1.00')), 25, 0x222222, 0x222222, 48); a.line([(24, 580), (396, 580)], 0x999999, 2); a.text('TOTAL', 24, 630, 46, 0x111111, al='l'); a.text('47.50', 396, 630, 46, 0x111111, al='r'); a.text('CASH, NOT EXCUSES', 210, 700, 24, 0x666666); x = 40; [a.rect(40 + 9 * i, 760, 40 + 9 * i + (2 + (i * 7) % 6), 880, 0x111111) for i in range(38)]; a.text('GRAZIE. NOW PAY.', 210, 930, 32, 0x222222)


@label(720, 320, 0xf4d58d)
def ticket(a): a.grad(0, 0, 720, 320, 0xffe3a0, 0xf0b94a); a.rect(18, 18, 702, 302, None, 10, 0xb3201f, 5); a.line([(540, 24), (540, 296)], 0xb3201f, 4); a.text('ADMIT ONE', 280, 110, 78, 0xb3201f, 480); a.text('BLOK CINEMA', 280, 186, 36, 0x7a1a10); a.text('SEAT 12B. NO, NOT 12A.', 280, 240, 26, 0x7a1a10); a.text('0417', 622, 160, 54, 0xb3201f)


@label(620, 860, 0xfbfaf4)
def contract(a): a.text('LEASE AGREEMENT', 310, 70, 46, 0x1b1f2a); a.line([(60, 104), (560, 104)], 0x1b1f2a, 3); [a.rect(60, 140 + 30 * i, 560 - (i * 67) % 170, 150 + 30 * i, 0x9aa0ab, 3) for i in range(14)]; a.rect(60, 572, 560, 612, 0xfff1a8); a.text('TENANT PAYS FOR EVERYTHING', 310, 592, 26, 0xb3201f); a.line([(70, 760), (300, 760)], 0x1b1f2a, 3); a.line([(80, 742), (110, 700), (130, 752), (165, 705), (190, 748), (240, 720), (290, 735)], 0x1c3fa8, 5); a.text('SIGN HERE', 185, 790, 22, 0x666666); a.oval(460, 730, 70, None, None, 0xc1121f, 8); a.text('DENIED', 460, 730, 32, 0xc1121f)


@label(640, 860, 0xf3efe2)
def newspaper(a): a.text('THE DAILY BLOK', 320, 60, 66, 0x161616, 590); a.line([(24, 104), (616, 104)], 0x161616, 4); a.text('PIZZA THEFT ROCKS TOWN', 320, 150, 46, 0x161616, 590); a.rect(24, 190, 616, 470, 0xc9c4b6); a.oval(320, 330, 120, None, 0xe0a24a, 0x7a5a2a, 6); a.poly([(320, 330), (430, 262), (445, 370)], 0xc9c4b6); [a.oval(320 + 62 * math.cos(q), 330 + 62 * math.sin(q), 15, None, 0x9c3a2c) for q in (1.2, 2.3, 3.4, 4.6)]; a.text('ONE SLICE STILL MISSING', 320, 496, 24, 0x444444); [a.rect(24 + 204 * c, 526 + 22 * i, 24 + 204 * c + 184 - (i * 37 + c * 23) % 60, 535 + 22 * i, 0x8d897d, 2) for c in range(3) for i in range(14)]


@label(560, 800, 0x1f6b57)
def book(a): a.grad(0, 0, 560, 800, 0x24806a, 0x12463a); a.rect(28, 28, 532, 772, None, 10, 0xe6c15a, 5); a.text('HOW TO WIN', 280, 190, 68, 0xffe9b0, 450); a.text('ARGUMENTS', 280, 262, 68, 0xffe9b0, 450); a.text('YOU STARTED', 280, 328, 40, 0xffffff, 450); a.star(280, 490, 90, 0xe6c15a); a.text('VOLUME 9', 280, 640, 34, 0xffffff); a.text('B. IX', 280, 716, 44, 0xffe9b0)


@label(560, 740, 0xfffaf0)
def map_(a): a.rect(0, 0, 560, 740, 0xe9e2c8); [a.rect(x, 0, x + 34, 740, 0xffffff) for x in (110, 300, 470)]; [a.rect(0, y, 560, y + 34, 0xffffff) for y in (130, 340, 560)]; a.rect(150, 170, 294, 334, 0x9fd18b, 12); a.poly([(0, 640), (560, 600), (560, 740), (0, 740)], 0x8ecae6); a.line([(60, 700), (127, 577), (127, 357), (317, 357), (317, 147), (487, 147), (487, 60)], 0xd62828, 9); a.text('X', 487, 60, 78, 0xd62828); a.text('TREASURE (PROBABLY)', 280, 30, 26, 0x5a4a2a)


@label(700, 480, 0xf2e8d0)
def envelope(a): a.rect(0, 0, 700, 480, 0xf6eedb); a.line([(0, 0), (350, 270), (700, 0)], 0xcbbd98, 5); a.text('FINAL NOTICE', 350, 380, 60, 0xc1121f); a.text('(THE ONE AFTER THE LAST ONE)', 350, 430, 20, 0x7a6a4a)


@label(640, 640, 0xffffff)
def pizzabox(a): a.rect(0, 0, 640, 640, 0xfaf4e8); a.oval(320, 300, 268, None, None, 0xc1121f, 12); a.oval(320, 300, 246, None, None, 0x2f7d4f, 6); a.text("TONY'S", 320, 215, 100, 0xc1121f); a.poly([(320, 505), (225, 300), (415, 300)], 0xffc857); a.rect(214, 280, 426, 308, 0xc97a2c, 12); [a.oval(x, y, 21, None, 0xb3261e) for x, y in ((290, 345), (350, 360), (318, 420))]; a.text('HOT. FLAT. SQUARE.', 320, 606, 30, 0x2f7d4f)


@label(700, 360, 0xffffff)
def fries(a): a.rect(0, 0, 700, 360, 0xd62828); [(a.star(x, 160, 86, 0xffd23f), a.text('FRY DAY', x, 290, 54, 0xffffff)) for x in (175, 525)]


@label(900, 420, 0xffffff)
def popcorn(a): [a.rect(i * 75, 0, i * 75 + 38, 420, 0xd62828) for i in range(12)]; [(a.oval(x, 200, 150, 88, 0xfff4e3, 0xd62828, 9), a.text('POP!', x, 200, 104, 0xd62828)) for x in (225, 675)]


@label(640, 460, 0xb89b78)
def fragile(a): a.rect(0, 0, 640, 460, 0xb8926a); [a.line([(0, 9 * i), (640, 9 * i + 3)], 0xb08a62, 1.4) for i in range(52)]; a.text('FRAGILE', 320, 130, 118, 0xb3201f, 560); a.text('(EMOTIONALLY)', 320, 210, 40, 0xb3201f); [a.poly([(x, 420), (x, 330), (x - 26, 330), (x + 10, 280), (x + 46, 330), (x + 20, 330), (x + 20, 420)], 0x3a2a1a) for x in (240, 380)]; a.rect(200, 424, 440, 434, 0x3a2a1a)


@label(620, 300, 0x222222)
def protein(a): [(a.rect(x - 155, 0, x + 155, 300, 0x14171f), a.poly([(x - 155, 215), (x + 155, 150), (x + 155, 205), (x - 155, 270)], 0xd7ff2f), a.text('GAINZ', x, 82, 92, 0xffffff, 280), a.text('WHEY TOO MUCH', x, 134, 22, 0xd7ff2f)) for x in (155, 465)]


@label(620, 320, 0xffffff)
def spray(a): [(a.rect(x - 155, 0, x + 155, 320, 0x12a4d9), a.oval(x, 120, 100, None, 0xffffff), a.text('SPOTLESS', x, 105, 46, 0x0b6fa0, 190), a.text('-ISH', x, 150, 38, 0xd62828), a.text('KILLS 99% OF VIBES', x, 262, 24, 0xffffff)) for x in (155, 465)]


@label(520, 520, 0xffffff)
def stop(a): a.rect(0, 0, 520, 520, 0xc1121f); a.text('STOP', 260, 250, 170, 0xffffff, 440); a.text('(PLEASE)', 260, 370, 44, 0xffffff)


@label(420, 560, 0xfafafa)
def flour(a): a.rect(0, 0, 420, 560, 0xf4ecd9); a.rect(0, 120, 420, 380, 0x1f5fa8); a.text('FLOUR', 210, 205, 96, 0xffffff, 380); a.text('POWER', 210, 300, 66, 0xffd23f, 380); a.text('5 LB OF FUTURE MESS', 210, 460, 28, 0x1f5fa8)


@label(600, 260, 0xffffff)
def paint(a): [(a.rect(x - 150, 0, x + 150, 260, 0xffffff), a.rect(x - 150, 170, x + 150, 260, 0xff7f51), a.text('PAINT', x, 70, 74, 0x222831), a.text('BEIGE NO. 42', x, 130, 26, 0x777777), a.text('SURPRISE: IT IS ORANGE', x, 214, 20, 0xffffff)) for x in (150, 450)]


@label(480, 480, 0xf4efe2)
def clockface(a): a.oval(240, 240, 232, None, 0xfffdf5, 0x222831, 8); [a.line([(240 + 205 * math.cos(q), 240 + 205 * math.sin(q)), (240 + 180 * math.cos(q), 240 + 180 * math.sin(q))], 0x222831, 7) for q in [math.pi / 6 * i for i in range(12)]]; [a.text(str(n), 240 + 148 * math.sin(n * math.pi / 6), 240 - 148 * math.cos(n * math.pi / 6), 44, 0x222831) for n in (12, 3, 6, 9)]


# ------------------------------------------------------------------ moving screens: f(a, i, n, t) draws picture i of n, t = i / n
def bar(a, w, clock='9:41', c=0xffffff, bat=0.6): a.text(clock, 34, 26, 21, c, al='l'); [a.rect(w - 116 + 9 * k, 34 - 5 * k - 4, w - 110 + 9 * k, 34, c, 1) for k in range(4)]; a.rect(w - 66, 16, w - 28, 35, None, 5, c, 2); a.rect(w - 63, 19, w - 63 + 32 * bat, 32, c, 3)


@screen(400, 800, 8, 6, 4, 0xf2f2f7)
def phone_chat(a, i, n, t):
    a.rect(0, 0, 400, 104, 0xffffff); bar(a, 400, c=0x111111); a.oval(48, 74, 22, None, 0xff7f51); a.text('B', 48, 74, 26, 0xffffff); a.text('BRUTUS', 84, 66, 25, 0x111111, al='l'); a.text('typing...' if .15 < t < .35 or .6 < t < .75 else 'online', 84, 90, 16, 0x2f8f3a if .15 < t < .35 or .6 < t < .75 else 0x8a8f98, al='l'); y0 = -86 * S(cl((t - .75) / .06))
    M = [(0, 1, 'did you eat it?', 0), (0, 0, 'eat what', 0), (.08, 1, 'THE CAKE', 0), (.35, 1, 'IT HAD MY NAME ON IT', 1), (.5, 0, 'so that was a name', 1), (.75, 1, 'I am outside.', 1), (.9, 0, '...', 1)]; y = 126 + y0
    for t0, him, s, _ in M:
        k = S(cl((t - t0) / .03 + .001)) if t0 else 1
        if t >= t0:
            w = min(300, 36 + 13.4 * len(s)); x = 20 if him else 380 - w; a.rect(x, y + 14 * (1 - k), x + w, y + 58 + 14 * (1 - k), 0xe3e4ea if him else 0x2a8cff, 22) if y > 100 else None; y > 100 and a.text(s, x + w / 2, y + 30 + 14 * (1 - k), 23, 0x111111 if him else 0xffffff, w - 26); y += 78
    if .15 < t < .35 or .6 < t < .75: a.rect(20, y, 104, y + 50, 0xe3e4ea, 22); [a.oval(42 + 20 * k, y + 25 - 6 * max(0, math.sin(i * 1.4 - k)), 6, None, 0x8a8f98) for k in range(3)]
    a.rect(0, 724, 400, 800, 0xffffff); a.rect(18, 738, 382, 782, 0xf0f0f5, 22, 0xd0d2d8, 2); a.text('Message' + ('|' if i % 6 < 3 else ''), 40, 760, 20, 0x9aa0ab, al='l')


@screen(400, 800, 6, 5, 3, 0x101522)
def phone_call(a, i, n, t):
    a.grad(0, 0, 400, 800, 0x263a6b, 0x0b1020); bar(a, 400); [a.oval(200, 290, 92 + 78 * ((t * 2 + k / 3) % 1), None, None, mixc(rgb(0x7fa0ff), rgb(0x1a2850), (t * 2 + k / 3) % 1), 4) for k in range(3)]; a.oval(200, 290, 86, None, 0xb8a1d9); a.rect(150, 246, 250, 340, 0xf0c9a4, 14); a.rect(142, 226, 258, 262, 0xe8e8ee, 14); [a.oval(x, 288, 15, None, 0xffffff, 0xd9a83a, 4) for x in (176, 224)]; [a.oval(x, 289, 5, None, 0x222222) for x in (176, 224)]; a.arc(200, 306, 22, 14, 20, 160, 0x7a3b2a, 5)
    a.text('GRANDMA', 200, 450, 48, 0xffffff); a.text('calling' + '.' * (1 + i // 4 % 3), 200, 498, 24, 0xb9c6ea); j = 5 * math.sin(i * 1.9) * (1 if t % .5 < .3 else 0)
    [(a.oval(x + (j if c == 0x34c759 else 0), 670, 48, None, c), a.rect(x - 24 + (j if c == 0x34c759 else 0), 662, x + 24 + (j if c == 0x34c759 else 0), 678, 0xffffff, 8)) for x, c in ((100, 0xff3b30), (300, 0x34c759))]


@screen(400, 800, 6, 6, 3, 0xe8ecef)
def phone_map(a, i, n, t):
    o = -260 * t; [a.rect(0, y + o % 130 - 130, 400, y + o % 130 - 104, 0xffffff) for y in range(0, 1100, 130)]; [a.rect(x, 0, x + 30, 800, 0xffffff) for x in (60, 300)]; [a.rect(104, y + o % 260 - 260 + 40, 286, y + o % 260 - 260 + 122, (0xbfe3b0, 0xd9dde2)[k % 2], 8) for k, y in enumerate(range(0, 1300, 130))]
    a.rect(176, 0, 224, 800, 0xffffff); a.rect(188, 0, 212, 560, 0x2a8cff); a.oval(200, 560, 30 + 6 * math.sin(6.283 * t * 3), None, 0xbfd9ff); a.poly([(200, 530), (224, 584), (200, 570), (176, 584)], 0x1f5fd0); a.rect(0, 0, 400, 150, 0x1b8a4b); bar(a, 400); a.poly([(54, 74), (84, 104), (64, 104), (64, 132), (44, 132), (44, 104), (24, 104)], 0xffffff); a.text(f'{max(10, 300 - int(30 * int(t * 10)))} ft', 110, 88, 40, 0xffffff, al='l'); a.text('MAIN AVENUE', 110, 126, 24, 0xd7f5e2, al='l'); a.rect(0, 690, 400, 800, 0xffffff); a.text(f'{max(1, 4 - int(t * 4))} min', 30, 734, 40, 0x1b8a4b, al='l'); a.text('PIZZA, FASTEST ROUTE', 30, 774, 19, 0x666666, al='l')


@screen(400, 800, 6, 5, 4, 0xffffff)
def phone_bank(a, i, n, t):
    a.grad(0, 0, 400, 330, 0x1f3c88, 0x3f62bd); bar(a, 400); a.text('BLOK BANK', 200, 86, 26, 0xc9d6ff); v = 214.08 * (1 - S(cl((t - .1) / .6))) + .37 * S(cl((t - .1) / .6)); a.text(f'${v:,.2f}', 200, 170, 78 if t < .72 else 78 + 10 * math.sin(i * 1.6), 0xffffff if t < .5 else 0xff9f9f, 350); a.text('AVAILABLE. BARELY.', 200, 240, 22, 0xc9d6ff)
    for k, (s, p) in enumerate((("TONY'S PIZZA", '-47.50'), ('MYSTERY GYM FEE', '-89.00'), ('GLITTER, 5 KG', '-64.21'), ('PARKING FINE', '-13.00'))):
        q = S(cl((t - .1 - .15 * k) / .08)); y = 370 + 98 * k; q > 0 and (a.rect(20 + 60 * (1 - q), y, 380, y + 82, 0xf3f5fa, 16), a.oval(62 + 60 * (1 - q), y + 41, 22, None, (0xff7f51, 0x2ec4b6, 0xff4f9a, 0xffb703)[k]), a.text(s, 98 + 60 * (1 - q), y + 41, 20, 0x222831, 176, al='l'), a.text(p, 364, y + 41, 24, 0xc1121f, al='r'))


@screen(640, 480, 6, 5, 3, 0x9ad4ff)
def tablet_game(a, i, n, t):
    a.grad(0, 0, 640, 480, 0x5fc9f8, 0xd6f3ff); [a.oval((x - 640 * t * .5) % 760 - 60, y, 50, 22, 0xffffff) for x, y in ((80, 90), (330, 60), (560, 120))]; [a.rect((80 * k - 640 * t) % 720 - 80, 380, (80 * k - 640 * t) % 720, 480, (0x6bbf59, 0x5aa94a)[k % 2]) for k in range(9)]; [a.rect(0, 380, 640, 392, 0x8ee07a)]
    ox = (520 - 640 * t) % 640; a.rect(ox - 22, 330, ox + 22, 380, 0xb5651d, 6, 0x7a3f10, 4); jump = max(0, math.sin(math.pi * cl((190 - abs(ox - 150)) / 190))) * 120 if abs(ox - 150) < 190 else 0; y = 380 - jump; a.rect(124, y - 74, 176, y - 22, 0xd9a441, 8); a.rect(122, y - 112, 178, y - 66, 0xf2cfae, 8); a.rect(118, y - 124, 182, y - 100, 0x4a2f22, 8); a.oval(162, y - 88, 5, None, 0x222222); [a.rect(130 + 26 * k, y - 22 - (6 if (i + k) % 2 else 0), 146 + 26 * k, y, 0x55606e, 4) for k in range(2)]
    [a.oval((360 + 160 * k - 640 * t) % 640, 230 + 8 * math.sin(i + k), 16 * abs(math.cos(i * .5 + k)) + 3, 17, 0xffd23f, 0xd9930f, 3) for k in range(3)]; a.text(f'SCORE {1200 + int(t * 30) * 10}', 24, 34, 30, 0xffffff, al='l', out=0x1b4a6b, ow=3); a.text('BLOK RUN', 616, 34, 26, 0xffffff, al='r', out=0x1b4a6b, ow=3)


@screen(640, 440, 6, 5, 4, 0xffffff)
def laptop_mail(a, i, n, t):
    a.rect(0, 0, 640, 52, 0x3a86c8); a.text('NEW MESSAGE', 20, 27, 22, 0xffffff, al='l'); a.text('To:  the landlord', 24, 82, 21, 0x333333, al='l'); a.line([(20, 102), (620, 102)], 0xd9dde2, 2); a.text('Subject:  rent (a story)', 24, 128, 21, 0x333333, al='l'); a.line([(20, 148), (620, 148)], 0xd9dde2, 2)
    T = ('Dear sir, the money is on its way.', 'It is walking. It is a small money.', 'Please do not turn off the elevator', 'again, Brutus had to carry the couch.'); c = int(cl(t / .85) * sum(map(len, T))); y = 184
    for s in T:
        q = s[:max(0, c)]; a.text(q + ('|' if 0 <= c <= len(s) and i % 4 < 2 else ''), 24, y, 22, 0x222831, al='l') if q else None; c -= len(s); y += 38
    a.rect(24, 376, 150, 420, 0x2a8cff if t < .92 else 0x34c759, 10); a.text('SEND' if t < .92 else 'SENT!', 87, 398, 22, 0xffffff)


@screen(640, 440, 6, 5, 4, 0x0c1220)
def laptop_chart(a, i, n, t):
    a.text('BIX ENTERPRISES: PROFIT', 24, 32, 24, 0xffffff, al='l'); [a.line([(50, 80 + 60 * k), (610, 80 + 60 * k)], 0x24304a, 2) for k in range(6)]; V = [.5, .56, .52, .63, .6, .74, .7, .86, .92, .4, .12, .05]; m = 1 + t * 11; P = [(60 + 48 * k, 380 - 290 * V[k]) for k in range(int(m) + 1)]
    if int(m) < 11: k = int(m); f = m - k; P.append((60 + 48 * (k + f), 380 - 290 * (V[k] * (1 - f) + V[k + 1] * f)))
    c = 0x37e08a if m < 8.6 else 0xff4d5a; len(P) > 1 and a.line(P, c, 7); a.oval(*P[-1], 10 + 3 * math.sin(i), None, c); m > 9.5 and i % 4 < 3 and a.text('OOPS', 330, 190, 110, 0xff4d5a, out=0x0c1220, ow=8)


@screen(320, 240, 5, 4, 6, 0xb9d6b0)
def pos_ok(a, i, n, t):
    if t < .45: a.rect(0, 0, 320, 240, 0xe8f0ff); a.text('$47.50', 160, 70, 58, 0x1b2a4a); a.text('PROCESSING', 160, 130, 24, 0x5a6a8a); [a.oval(110 + 33 * k, 180, 12 if (i // 1) % 4 == k else 7, None, 0x2a6fd0) for k in range(4)]
    else: a.rect(0, 0, 320, 240, 0x1f9d55); k = S(cl((t - .45) / .08)); a.oval(160, 92, 54 * k, None, 0xffffff); k > .8 and a.line([(134, 94), (153, 114), (188, 72)], 0x1f9d55, 13); a.text('APPROVED', 160, 188, 42, 0xffffff)


@screen(320, 240, 5, 4, 6, 0xb9d6b0)
def pos_no(a, i, n, t):
    if t < .45: a.rect(0, 0, 320, 240, 0xe8f0ff); a.text('$47.50', 160, 70, 58, 0x1b2a4a); a.text('PROCESSING', 160, 130, 24, 0x5a6a8a); [a.oval(110 + 33 * k, 180, 12 if (i // 1) % 4 == k else 7, None, 0x2a6fd0) for k in range(4)]
    else: a.rect(0, 0, 320, 240, 0xc1121f if i % 4 < 3 else 0x7d0a14); a.line([(126, 58), (194, 126)], 0xffffff, 15); a.line([(194, 58), (126, 126)], 0xffffff, 15); a.text('DECLINED', 160, 176, 42, 0xffffff); a.text('(AGAIN)', 160, 214, 22, 0xffd0d4)


@screen(360, 150, 5, 4, 5, 0xb7cf9b)
def scale_lcd(a, i, n, t): v = 142.6 if t < .3 else 142.6 + 68.9 * S(cl((t - .3) / .3)) + (0 if t > .7 else 3 * math.sin(i * 2.2)); a.text(f'{v:.1f}', 176, 84, 100, 0x1d2a16, 230, al='c'); a.text('LB', 330, 104, 34, 0x1d2a16) ; t > .72 and i % 4 < 2 and a.text('ONE AT A TIME', 100, 24, 17, 0x1d2a16)


@screen(360, 150, 5, 4, 6, 0xb7cf9b)
def calc_lcd(a, i, n, t): s = ('4', '47', '47.5', '47.5 x', '47.5 x 1', '47.5 x 12', '= 570.00', '= 570.00', 'NO.', 'NO.')[int(t * 10)]; a.text(s, 340, 80, 74, 0x1d2a16, 320, al='r')


@screen(420, 170, 5, 4, 6, 0x140606)
def alarm_lcd(a, i, n, t): c = 0xff3b30; s = '6:59' if t < .5 else '7:00'; a.text(s.replace(':', ' ' if i % 6 == 2 else ':'), 180, 98, 128, c if t < .5 or i % 2 else 0x5a1512, 280); a.text('AM', 372, 70, 34, c); t >= .5 and a.text('GET UP', 372, 126, 21, c if i % 2 else 0x5a1512)


@screen(480, 320, 6, 5, 3, 0x05070c)
def camera_lcd(a, i, n, t):
    a.grad(0, 0, 480, 200, 0x7cc6ff, 0xdff3ff); a.rect(0, 200, 480, 320, 0x8a94a0); x = 240 + 60 * math.sin(6.283 * t); a.rect(x - 60, 150, x + 60, 280, 0xd94a3a, 14); a.rect(x - 34, 88, x + 34, 156, 0xf2cfae, 10); a.rect(x - 38, 70, x + 38, 100, 0xf4d27a, 8); [a.oval(x + q, 122, 5, None, 0x222222) for q in (-14, 14)]; a.arc(x, 130, 14, 9, 20, 160, 0x7a3b2a, 4)
    [a.line(P, 0xffffff, 4) for P in ([(24, 60), (24, 24), (60, 24)], [(420, 24), (456, 24), (456, 60)], [(24, 260), (24, 296), (60, 296)], [(420, 296), (456, 296), (456, 260)])]; a.rect(x - 46, 74, x + 46, 166, None, 4, 0x53ff7a, 3); i % 10 < 6 and a.oval(44, 48, 9, None, 0xff3b30); a.text('REC 00:%02d' % (10 + int(t * 3)), 62, 48, 20, 0xffffff, al='l')


@screen(360, 270, 6, 4, 3, 0x0a1a0f)
def handheld(a, i, n, t):
    a.rect(0, 0, 360, 270, 0x9bbc0f); [a.rect(0, y, 360, y + 1, 0x8bac0f) for y in range(0, 270, 6)]; bx = 180 + 130 * (2 * abs(2 * (t % .5) - .5) * 2 - 1); by = 60 + 150 * abs(2 * ((t * 2) % 1) - 1); [a.rect(12 + 48 * k, 20 + 18 * r, 54 + 48 * k, 34 + 18 * r, 0x306230, 2) for k in range(7) for r in range(2) if not (k + r * 3 + int(t * 6)) % 5 == 0]; a.rect(bx - 34, 240, bx + 34, 250, 0x0f380f, 3); a.rect(bx - 6, by, bx + 6, by + 12, 0x0f380f)


@screen(300, 300, 5, 4, 6, 0x0a0c10)
def watch_face(a, i, n, t): a.oval(150, 150, 146, None, 0x0a0c10); a.arc(150, 150, 128, 128, -90, -90 + 330 * S(cl(t * 1.4)), 0x37e08a, 16); a.arc(150, 150, 104, 104, -90, -90 + 60, 0xff4f9a, 16); a.text('10:08', 150, 132, 62, 0xffffff); k = 1 + .25 * max(0, math.sin(i * 1.6)); a.oval(108, 198, 10 * k, None, 0xff3b30); a.text(f'{118 + int(40 * t)}', 160, 198, 32, 0xffffff)


@screen(200, 120, 5, 4, 5, 0xf08a24)
def radio_lcd(a, i, n, t): a.rect(0, 0, 200, 120, 0xffa53a); a.text('CH 7', 100, 36, 34, 0x3a1c00); [a.rect(24 + 16 * k, 100 - 38 * abs(math.sin(i * 1.1 + k * 1.7)), 34 + 16 * k, 100, 0x3a1c00) for k in range(10)]


def atlas(n):
    w, h, c, r, step, bg, f = SCREEN[n]; W = Image.new('RGB', (w * c, h * r))
    for i in range(c * r): a = A(w, h, bg); f(a, i, c * r, i / (c * r)); W.paste(a.im.resize((w, h), Image.LANCZOS), (i % c * w, i // c * h))
    W.save(os.path.join(OUT, 'scr_' + n + '.png'))


def path(n, scr=False):
    p = os.path.join(OUT, ('scr_' if scr else '') + n + '.png')
    if not os.path.exists(p) or os.path.getmtime(p) < os.path.getmtime(os.path.abspath(__file__)): os.makedirs(OUT, exist_ok=True); make(n)
    return p


def make(n):
    if n in SCREEN: atlas(n)
    else: w, h, bg, f = LABEL[n]; a = A(w, h, bg); f(a); a.im.resize((w, h), Image.LANCZOS).save(os.path.join(OUT, n + '.png'))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); N = sys.argv[1:] or list(LABEL) + list(SCREEN); [make(n) for n in N]; print(len(N), 'pictures in', OUT)
