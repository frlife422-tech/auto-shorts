"""Printed matter and screens of the third wave: hospital, school, office, Grandma's house. python3 -m city.art3"""
import math, random
from .art import *
from .art import A, rgb, mixc, board, bust, head, prices, slice_, barbell, BIX, BRUTUS, TONY, VO, SIND, SS
W, K = 0xffffff, 0x15161a
NURSE = dict(skin=0xeab891, hair=0xa8431f); DOC = dict(skin=0xa9714a, hair=0x2a2422, glasses=True); BOSS = dict(skin=0xf0c6a2, hair=0x5a4636, mood='flat')


def heart(a, x, y, s, c): a.oval(x - s * .48, y - s * .3, s * .52, None, c); a.oval(x + s * .48, y - s * .3, s * .52, None, c); a.poly([(x - s * .97, y - s * .1), (x + s * .97, y - s * .1), (x, y + s)], c)


def bone(a, x, y, L, r, c, rot=0.0):
    ca, sa = math.cos(rot), math.sin(rot); T = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca); a.poly([T(-L, -r * .5), T(L, -r * .5), T(L, r * .5), T(-L, r * .5)], c); [a.oval(*T(s * L, q * r * .55), r * .7, None, c) for s in (-1, 1) for q in (-1, 1)]


def hospital():
    B1, B2, T, N = 0xe6f4fb, 0x7cc4e4, 0x1597a5, 0x123a5a
    def vitals(a):                                                                # patient monitor
        a.rect(0, 0, 640, 420, 0x05090c); [a.line([(0, y), (640, y)], 0x0f2028, 1) for y in range(0, 420, 30)]; [a.line([(x, 0), (x, 420)], 0x0f2028, 1) for x in range(0, 640, 30)]
        P = []
        for i in range(0, 452, 3): t = (i % 113) / 113; P.append((i, 100 - (62 * math.exp(-((t - .4) / .018) ** 2) - 20 * math.exp(-((t - .46) / .02) ** 2) + 12 * math.exp(-((t - .22) / .04) ** 2) + 15 * math.exp(-((t - .68) / .06) ** 2))))
        a.line(P, 0x3dff7a, 4); a.line([(i, 220 - 26 * abs(math.sin(i / 36)) ** 1.6) for i in range(0, 452, 4)], 0x4fd8ff, 4); a.line([(i, 330 + 18 * math.sin(i / 52)) for i in range(0, 452, 5)], 0xffd23f, 4)
        for y, t, n, c in ((84, '72', 'HEART', 0x3dff7a), (200, '98', 'AIR', 0x4fd8ff), (316, '14', 'SNACKS', 0xffd23f)): a.text(n, 545, y - 44, 24, c); a.text(t, 545, y + 14, 88, c)
        a.text('PATIENT: FINE. DRAMATIC.', 230, 396, 26, 0x9fb4c0, 440)
    board('scr_vitals', 640, 420, 0, vitals)
    def xray(a):                                                                  # chest film with a slice of pizza in it
        a.rect(0, 0, 640, 760, 0x070b12); a.oval(320, 400, 236, 330, 0x142434); a.oval(320, 410, 200, 300, 0x0c1722); c = 0xa9c9de
        for i in range(7): y = 190 + 52 * i; [a.arc(320 + s * 14, y + 20, 178 - 5 * abs(3 - i), 60, 185 if s < 0 else 270, 270 if s < 0 else 355, c, 13) for s in (-1, 1)]
        [a.rect(300, 120 + 42 * i, 340, 152 + 42 * i, 0xc8dfee, 7) for i in range(13)]; a.line([(120, 150), (300, 170)], c, 18); a.line([(520, 150), (340, 170)], c, 18); a.poly([(255, 470), (395, 470), (325, 640)], 0xe8f4fb); a.rect(240, 446, 410, 480, 0xffffff, 14); [a.oval(x, y, 17, None, 0x7f9db0) for x, y in ((295, 512), (352, 508), (322, 566))]; a.oval(325, 540, 128, None, None, 0xff4a4a, 7); a.text('FOUND IT', 325, 706, 46, 0xff6a6a); a.text('L', 60, 60, 56, 0xffffff)
    board('hos_xray', 640, 760, 0, xray)
    def hand(a):
        a.rect(0, 0, 640, 760, 0x070b12); c = 0xb8d4e6
        for i, (x, L, r) in enumerate(((170, 170, -.42), (250, 250, -.16), (330, 275, 0), (408, 250, .14), (492, 175, .36))):
            for j in range(3): t = 330 - L * (j + .5) / 3; bone(a, x + math.sin(r) * (330 - t) * .5, t, L * .115, 17 - 2 * j, c, r + math.pi / 2)
            bone(a, 230 + 46 * i, 430, 62, 17, c, math.pi / 2 + r * .5)
        [a.oval(250 + 40 * (i % 4), 525 + 38 * (i // 4), 25, None, c) for i in range(8)]; bone(a, 285, 660, 66, 32, c, math.pi / 2); bone(a, 365, 660, 66, 26, c, math.pi / 2); a.rect(330, 20, 640, 78, 0x070b12); a.text('HIGH-FIVE INJURY', 466, 46, 34, 0xffd23f, 300)
    board('hos_hand', 640, 760, 0, hand)
    def eyes(a):
        a.rect(12, 12, 588, 888, None, 0, 0x1f2430, 5)
        for i, (t, s) in enumerate((('P', 190), ('I Z', 140), ('Z A I', 104), ('S N O T', 78), ('M E D I C', 58), ('I N E B U T', 42), ('NICE TRY BIX', 32))): a.text(t, 300, 122 + (0, 162, 290, 392, 474, 542, 598)[i], s, K, 520)
        a.rect(60, 760, 540, 772, 0x2a9d4a); a.text('READ THIS WITHOUT SQUINTING', 300, 822, 28, 0x555555, 520)
    board('hos_eyes', 600, 900, W, eyes)
    def wash(a):
        a.grad(0, 0, 600, 850, 0x8fd6ee, 0x2a9fc0); a.text('WASH', 300, 90, 130, W); a.text('YOUR HANDS', 300, 184, 70, W, 540); a.rect(190, 300, 410, 600, 0xf2c6a0, 40); [a.rect(186 + 58 * i, 240 + 14 * abs(i - 1.5), 236 + 58 * i, 420, 0xf2c6a0, 24) for i in range(4)]; a.rect(120, 430, 210, 482, 0xf2c6a0, 24)
        rnd = random.Random(4)
        for _ in range(34): x, y, r = rnd.uniform(110, 490), rnd.uniform(300, 640), rnd.uniform(12, 36); a.oval(x, y, r, None, 0xffffff); a.oval(x - r * .3, y - r * .3, r * .28, None, 0xbfe8f6)
        a.rect(40, 690, 560, 800, W, 18); a.text('YES, BOTH OF THEM', 300, 745, 48, 0x1a6f8a, 480)
    board('hos_wash', 600, 850, 0, wash)
    def musc(a):                                                                  # anatomy chart
        a.rect(14, 14, 586, 886, None, 0, N, 5); a.text('THE HUMAN BODY', 300, 70, 56, N, 520); a.text('(FIG. 1: BRUTUS)', 300, 122, 30, 0x5a6a7a); s = 0xd9705a; l = 0xe89a84; d = 0xa84434
        a.rect(250, 170, 350, 270, l, 20); a.rect(170, 280, 430, 520, s, 34); a.rect(182, 292, 296, 380, l, 26); a.rect(304, 292, 418, 380, l, 26); [a.rect(238 + 66 * i, 394 + 40 * j, 296 + 66 * i, 428 + 40 * j, l, 10) for i in range(2) for j in range(3)]
        for q in (-1, 1): None; x0, x1 = sorted((300 + q * 138, 300 + q * 206)); a.rect(x0, 284, x1, 400, l, 30); a.rect(x0 + 6, 396, x1 - 6, 520, s, 24); a.rect(x0 + 12, 516, x1 - 12, 560, 0xf2c6a0, 12); x0, x1 = sorted((300 + q * 10, 300 + q * 108)); a.rect(x0, 528, x1, 680, s, 28); a.rect(x0 + 12, 536, x1 - 34, 660, l, 22); a.rect(x0 + 10, 676, x1 - 10, 810, s, 24)
        for x, y, u, v, t in ((90, 210, 262, 215, 'EMPTY'), (92, 344, 200, 334, 'CHEST'), (512, 340, 470, 344, 'ALSO CHEST'), (506, 610, 398, 600, 'NEVER SKIPPED'), (88, 620, 206, 740, 'CALF (SMALL COW)')): a.line([(x, y + 18), (u, v)], N, 3); a.rect(x - 84, y - 20, x + 84, y + 20, 0xfff3cf, 8, N, 2); a.text(t, x, y, 24, N, 150)
    board('hos_body', 600, 900, 0xfaf6ea, musc)
    def take(a): a.rect(0, 0, 900, 520, N); a.text('NOW SERVING', 450, 78, 70, B2); a.rect(90, 136, 420, 400, 0x050a10, 16); a.text('0004', 255, 270, 150, 0xff5a3a, 300); a.text('YOU ARE', 660, 176, 50, W); a.text('0873', 660, 280, 150, 0xffd23f, 380); a.text('AVERAGE WAIT: YES', 450, 462, 44, B2, 800)
    board('hos_queue', 900, 520, 0, take)
    def bill(a): a.text('YOUR BILL', 300, 70, 76, N); a.rect(40, 116, 560, 122, N); prices(a, 50, 176, 500, (('BAND-AID', '$900'), ('LOOKING AT YOU', '$450'), ('CHAIR (SITTING)', '$120'), ('AIR', '$75'), ('ASKING PRICE', '$60'), ('LOLLIPOP', 'FREE!')), 42, K, 0xc8202a, 78); a.rect(40, 660, 560, 760, 0xffe28a, 14); a.text('GET WELL (FINANCIALLY)', 300, 710, 36, N, 480)
    board('hos_bill', 600, 800, W, bill)
    def quiet(a): a.rect(0, 0, 700, 420, T); a.rect(14, 14, 686, 406, None, 20, W, 5); a.text('QUIET PLEASE', 350, 110, 84, W, 600); a.text('SOMEONE IS PRETENDING', 350, 218, 44, 0xd6f5f2, 600); a.text('TO BE SICK', 350, 276, 44, 0xd6f5f2); heart(a, 350, 344, 28, 0xff8fa3)
    board('hos_quiet', 700, 420, 0, quiet)
    def chart(a): a.rect(0, 0, 640, 400, 0xeef6fb); a.rect(0, 0, 640, 56, N); a.text('PATIENT: BIX', 24, 30, 32, W, al='l'); a.text('BED 2', 616, 30, 32, B2, al='r'); [(a.text(k, 30, 104 + 48 * i, 28, 0x5a6a7a, al='l'), a.text(v, 610, 104 + 48 * i, 28, K, al='r')) for i, (k, v) in enumerate((('SAYS', '"DYING"'), ('ACTUALLY', 'HICCUPS'), ('ALLERGIES', 'WORK'), ('LAST MEAL', 'NOW'), ('INSURANCE', 'BRUTUS')))]; a.rect(24, 342, 616, 384, 0x2a9d4a, 8); a.text('DISCHARGE. PLEASE.', 320, 363, 28, W)
    board('scr_chart', 640, 400, 0, chart)
    def ward(a):                                                                  # reception screen: beds
        a.rect(0, 0, 640, 400, 0x0d2436); a.text('BRICKVILLE GENERAL', 320, 34, 34, W)
        for i in range(8): x, y = 30 + 150 * (i % 4), 74 + 156 * (i // 4); c = (0x2a9d4a, 0xd9a441, 0x2a9d4a, 0xc8402a)[(i * 3) % 4]; a.rect(x, y, x + 130, y + 136, 0x16384f, 10); a.rect(x, y, x + 130, y + 30, c, 8); a.text('BED %d' % (i + 1), x + 65, y + 16, 22, W); a.text(('FREE', 'NAP', 'BIX', 'OK', 'FREE', 'BIX?', 'OUCH', 'NOPE')[i], x + 65, y + 84, 36, 0xd7ecf8)
    board('scr_ward', 640, 400, 0, ward)
    def kid(a): a.rect(0, 0, 500, 380, 0xfffdf4); a.rect(0, 290, 500, 380, 0x9ad07a); a.oval(420, 70, 40, None, 0xffd23f); a.rect(60, 120, 260, 300, 0xbfe0f2, 4, 0x333333, 5); a.text('H', 160, 180, 80, 0x1597a5); a.rect(130, 230, 190, 300, 0x8a5a34); head(a, 350, 220, 42, **dict(NURSE)); a.text('THANK YOU NURS', 250, 345, 40, 0xc8402a, 440)
    board('hos_kid', 500, 380, 0, kid)


def school():
    G, C = 0x1f4d3a, 0xf4f1e4
    def lesson(a):                                                                # the long green board
        a.grad(0, 0, 1600, 520, 0x25583f, 0x1d4834); rnd = random.Random(5); [a.oval(rnd.uniform(0, 1600), rnd.uniform(0, 520), rnd.uniform(60, 180), rnd.uniform(16, 40), mixc(rgb(0x215039), (255, 255, 255), .035)) for _ in range(26)]
        a.text('TODAY: FRACTIONS', 60, 64, 62, C, al='l'); a.line([(60, 104), (640, 108)], 0xffe28a, 5); cx, cy, r = 250, 252, 112
        a.oval(cx, cy, r, None, None, C, 7); [a.line([(cx - r * math.cos(k * math.pi / 4), cy - r * math.sin(k * math.pi / 4)), (cx + r * math.cos(k * math.pi / 4), cy + r * math.sin(k * math.pi / 4))], C, 5) for k in range(4)]; [a.oval(cx + r * .62 * math.cos(q), cy + r * .62 * math.sin(q), 14, None, 0xff9db0) for q in (.4, 1.2, 2.0, 2.75, 3.5, 4.3, 5.1, 5.9)]
        a.text('1 PIZZA = 8/8', 690, 214, 56, C); a.text('BIX TOOK 7/8', 690, 292, 56, 0xffe28a); a.text('BRUTUS GOT 1/8', 690, 370, 56, 0xff9db0); a.text('IS THIS FAIR?', 1220, 84, 64, C); a.rect(1010, 140, 1430, 400, None, 14, C, 6); a.text('BIX SAYS: YES', 1220, 208, 46, 0xffe28a); a.text('EVERYONE: NO', 1220, 276, 46, C); a.text('MATH: ALSO NO', 1220, 344, 46, 0x9fe0ff); a.text('HOMEWORK: BRING PIZZA', 800, 470, 50, 0xffe28a)
    board('sch_board', 1600, 520, 0, lesson)
    def test_(a):                                                                 # Bix's test: the F has room to become something else
        a.rect(0, 0, 1040, 760, 0xfdfcf6); [a.line([(0, 150 + 60 * i), (1040, 150 + 60 * i)], 0xcfe0f2, 3) for i in range(11)]; a.line([(70, 0), (70, 760)], 0xf0a0a0, 4); a.text('MATH TEST', 100, 78, 74, 0x2457a6, al='l'); a.text('NAME: BIX', 100, 186, 54, K, al='l')
        [a.text(t, 100, 306 + 100 * i, 50, K, 480, al='l') for i, t in enumerate(('2 + 2 = PIZZA', '9 - 1 = NO', '7 x 6 = LATER', '1/2 OF 8 = MINE'))]; R = 0xd4202a; [a.line([(576, 316 + 100 * i), (604, 296 + 100 * i)], R, 9) or a.line([(576, 296 + 100 * i), (604, 316 + 100 * i)], R, 9) for i in range(4)]
        a.line([(680, 330), (680, 690)], R, 44); a.line([(660, 330), (850, 330)], R, 44); a.line([(660, 500), (830, 500)], R, 44)
    board('sch_test', 1040, 760, W, test_)
    def abc(a):
        cs = (0xe63946, 0xf4a261, 0x2a9d8f, 0x457b9d, 0xe9a92a, 0x6a4c93)
        for i in range(26):
            x = 100 * i; a.rect(x + 4, 6, x + 96, 154, W, 10, cs[i % 6], 6); a.text(chr(65 + i), x + 34, 66, 62, cs[i % 6]); a.text(chr(97 + i), x + 72, 74, 44, K)
            a.text(('APPLE', 'BIX', 'CHEESE', 'DOUGH', 'EGG', 'FORK', 'GYM', 'HUNGRY', 'ICE', 'JUICE', 'KETCHUP', 'LUNCH', 'MORE', 'NAP', 'OVEN', 'PIZZA', 'QUIET', 'RENT', 'SLICE', 'TONY', 'UH-OH', 'VAN', 'WAFFLE', 'X-TRA', 'YUM', 'ZZZ')[i], x + 50, 126, 20, 0x444444, 80)
    board('sch_abc', 2600, 160, 0xfff4cf, abc)
    def rules(a): a.rect(0, 0, 600, 120, 0x2b6fc4); a.text('CLASS RULES', 300, 62, 70, W, 540); [(a.oval(62, 190 + 92 * i, 28, None, (0xe63946, 0xf4a261, 0x2a9d8f, 0x457b9d, 0x6a4c93, 0xe9a92a)[i]), a.text(str(i + 1), 62, 190 + 92 * i, 34, W), a.text(t, 112, 190 + 92 * i, 36, K, 460, al='l')) for i, t in enumerate(('RAISE YOUR HAND', 'ONLY ONE HAND', 'NO FLEXING IN CLASS', 'GLUE IS NOT FOOD', 'STILL NOT FOOD', 'BE KIND'))]
    board('sch_rules', 600, 760, 0xfffdf2, rules)
    def stars(a):
        a.rect(0, 0, 640, 90, 0xf2b705); a.text('STAR CHART', 320, 46, 60, 0x3a2a00)
        for i, (n, k) in enumerate((('MAYA', 9), ('LEO', 7), ('ZOE', 8), ('BRUTUS', 10), ('BIX', 0))): y = 134 + 66 * i; a.rect(16, y - 28, 624, y + 28, 0xf4f8ff if i % 2 else 0xe4eefb, 6); a.text(n, 34, y, 34, K, 130, al='l'); [a.star(196 + 43 * j, y, 19, 0xffb703) for j in range(k)]; k or a.text('"PENDING"', 400, y, 32, 0xc8402a)
    board('sch_stars', 640, 460, W, stars)
    def d1(a): a.rect(0, 250, 480, 360, 0x86c96a); a.oval(400, 66, 40, None, 0xffc93a); [a.line([(400 + 50 * math.cos(q), 66 + 50 * math.sin(q)), (400 + 72 * math.cos(q), 66 + 72 * math.sin(q))], 0xffc93a, 6) for q in (0, .8, 1.6, 2.4, 3.2, 4, 4.8, 5.6)]; a.rect(70, 130, 220, 270, 0xf08a6a, 0, K, 5); a.poly([(54, 132), (236, 132), (145, 56)], 0x8a3a2a); a.rect(120, 200, 166, 270, 0x5a3a20); a.rect(280, 170, 330, 260, 0x3a86c8, 6); head(a, 305, 144, 25, **BIX); a.text('MY HOUSE', 230, 330, 34, W)
    def d2(a): a.rect(0, 0, 480, 360, 0xd7f0ff); a.rect(0, 280, 480, 360, 0xf2d79a); a.rect(150, 130, 330, 290, 0xe04a3a, 20); head(a, 240, 90, 56, **BRUTUS); a.rect(60, 150, 150, 190, 0xf2c6a0, 14); a.rect(330, 150, 420, 190, 0xf2c6a0, 14); a.text('STRONG MAN', 240, 326, 40, 0x7a2a1a)
    def d3(a): [a.rect(0, 60 * i, 480, 60 * i + 60, c) for i, c in enumerate((0xff6b6b, 0xffa94d, 0xffe066, 0x69db7c, 0x4dabf7, 0x9775fa))]; slice_(a, 240, 160, 110); a.text('ART', 420, 320, 44, W)
    def d4(a): a.rect(0, 0, 480, 360, 0xfff8e8); a.oval(200, 220, 110, 74, 0x8a5a34); a.oval(320, 150, 58, 52, 0x8a5a34); a.oval(345, 140, 9, None, K); a.oval(376, 160, 10, 8, K); [a.rect(120 + 50 * i, 270, 144 + 50 * i, 330, 0x8a5a34, 6) for i in range(4)]; a.line([(100, 200), (50, 130)], 0x8a5a34, 16); a.text('DOG (REAL SIZE)', 240, 44, 40, 0x3a6ea8, 440)
    [board('sch_draw%d' % (i + 1), 480, 360, 0xfffdf6, f) for i, f in enumerate((d1, d2, d3, d4))]
    def mp(a):                                                                    # map of the town
        a.rect(0, 0, 900, 600, 0x8fd0ee); a.oval(450, 310, 400, 250, 0xa8d98a); a.oval(560, 200, 130, 60, 0x5fb4e0); [a.line(P, 0xf6f1e2, 20) for P in ([(70, 330), (830, 330)], [(240, 130), (240, 500)], [(660, 120), (660, 500)], [(110, 450), (800, 450)])]; a.rect(380, 360, 520, 430, 0x6fc05a, 10); a.oval(450, 395, 18, None, 0x4fb0e0)
        for x, y, t, c in ((330, 290, 'PIZZA', 0xc9331f), (480, 290, 'MART', 0x1b8a4b), (170, 290, 'HOSPITAL', 0x1597a5), (170, 490, 'YOU', 0xe9a92a), (450, 490, 'TOWN HALL', 0x7a5a1e), (740, 220, 'FUNLAND', 0xb5179e), (330, 180, 'GRANDMA', 0xd98aa0), (740, 290, 'OFFICE', 0x6a8a1a)): a.rect(x - 58, y - 20, x + 58, y + 20, c, 8, W, 3); a.text(t, x, y, 24, W, 104)
        a.rect(0, 0, 900, 60, 0x2b6fc4); a.text('OUR TOWN: BRICKVILLE', 450, 31, 42, W)
    board('sch_map', 900, 600, 0, mp)
    def menu(a): a.rect(0, 0, 600, 110, 0xe63946); a.text('LUNCH MENU', 300, 56, 70, W, 540); [(a.text(d, 40, 170 + 86 * i, 40, 0x2b6fc4, al='l'), a.text(t, 180, 170 + 86 * i, 36, K, 390, al='l')) for i, (d, t) in enumerate((('MON', 'MEATLOAF'), ('TUE', "MONDAY'S LOAF"), ('WED', 'MYSTERY'), ('THU', 'SOLVED: LOAF'), ('FRI', 'PIZZA!!!')))]; slice_(a, 520, 510, 34); a.text('VEGGIES HAPPEN DAILY', 300, 630, 34, 0x2a9d4a, 520)
    board('sch_menu', 600, 690, 0xfffdf2, menu)
    def fair(a): a.grad(0, 0, 600, 800, 0x2a1a5a, 0x7a2f9a); [a.star(60 + (i * 137) % 500, 40 + (i * 83) % 330, 7 + i % 5, 0xffe9a0) for i in range(24)]; a.text('SCIENCE FAIR', 300, 120, 78, 0xffe28a, 540); a.poly([(150, 660), (450, 660), (350, 400), (250, 400)], 0x7a4a2a); a.poly([(250, 400), (350, 400), (380, 470), (320, 440), (300, 520), (270, 450), (220, 480)], 0xff5a2a); [a.oval(300 + 34 * math.cos(i), 330 - 14 * i, 24 - 2 * i, None, 0xff9a3a if i % 2 else 0xffd23f) for i in range(7)]; a.text('NO MORE VOLCANOES', 300, 726, 46, W, 520); a.text('(WE MEAN IT)', 300, 770, 28, 0xe9c9ff)
    board('sch_fair', 600, 800, 0, fair)
    def readp(a): a.rect(0, 0, 600, 800, 0x2a9d8f); a.oval(300, 380, 230, None, 0xffe28a); head(a, 300, 330, 110, **dict(VO)); a.poly([(110, 480), (300, 530), (490, 480), (490, 640), (300, 690), (110, 640)], W); a.line([(300, 530), (300, 690)], 0x999999, 4); [a.line([(140, 520 + 26 * i), (278, 558 + 26 * i)], 0x9aa4ae, 4) for i in range(4)]; [a.line([(460, 520 + 26 * i), (322, 558 + 26 * i)], 0x9aa4ae, 4) for i in range(4)]; a.text('READ A BOOK', 300, 84, 76, W, 540); a.text("IT WON'T TEXT BACK", 300, 748, 42, W, 520)
    board('sch_read', 600, 800, 0, readp)
    def frame_(a, n, who, y, sub): a.rect(0, 0, 420, 520, 0xb9d4e6); a.rect(0, 330, 420, 520, 0x8fb2c8); bust(a, 210, 220, 92, y, **who); a.rect(0, 440, 420, 520, 0x1f3a5f); a.text(n, 210, 466, 32, W, 390); a.text(sub, 210, 500, 21, 0xffd977, 390)
    board('sch_prin', 420, 520, 0, lambda a: frame_(a, 'THE PRINCIPAL', dict(skin=0xeebb94, hair=0x8a8a8a, glasses=True, mood='flat'), 0x3a4a5a, 'SHE ALREADY KNOWS'))
    def marq(a): a.rect(0, 0, 900, 420, 0xf8f4e4); a.rect(0, 0, 900, 90, 0x2b6fc4); a.text('BRICKVILLE SCHOOL', 450, 47, 58, W); a.text('WELCOME BACK', 450, 170, 92, K, 800); a.text('SCIENCE FAIR FRIDAY', 450, 262, 60, K, 800); a.text('LOST: ONE GYM TEACHER', 450, 346, 54, 0xc8202a, 800)
    board('sch_marquee', 900, 420, 0, marq)


def office():
    L, D, G = 0xa6d62e, 0x23292f, 0xe9edef
    def poster(img, t, sub, fn, c0, c1):
        def f(a): a.rect(0, 0, 700, 900, 0x0f1215); a.grad(50, 50, 650, 560, c0, c1); fn(a); a.rect(0, 560, 700, 900, 0x0f1215); a.rect(0, 0, 50, 900, 0x0f1215); a.rect(650, 0, 700, 900, 0x0f1215); a.rect(0, 0, 700, 50, 0x0f1215); a.text(t, 350, 652, 78, W, 600); a.rect(250, 712, 450, 716, L); a.text(sub[0], 350, 764, 34, 0xc9d0d6, 600); a.text(sub[1], 350, 810, 34, 0xc9d0d6, 600)
        board(img, 700, 900, 0, f)
    def mt(a): a.poly([(50, 560), (240, 230), (350, 400), (470, 170), (650, 560)], 0x4a6a86); a.poly([(400, 304), (470, 170), (536, 310), (490, 280), (464, 320), (440, 285)], W); a.rect(440, 134, 470, 172, 0xe63946)
    def team(a): [a.rect(110 + 170 * i, 330, 240 + 170 * i, 560, c, 24) for i, c in enumerate((0x3a86c8, 0xe63946, 0x2a9d8f))]; [head(a, 175 + 170 * i, 260, 50, **w) for i, w in enumerate((BIX, BRUTUS, dict(VO)))]
    def rope(a): a.rect(330, 50, 370, 300, 0xc9a060); a.oval(350, 340, 52, 62, 0x8a5a34); a.oval(350, 300, 34, 32, 0xd9a878); a.text('?', 480, 200, 200, W)
    poster('off_syn', 'SYNERGY', ("NOBODY KNOWS WHAT IT IS.", 'WE NEED MORE OF IT.'), mt, 0xffb86a, 0x7a9ec8); poster('off_team', 'TEAMWORK', ('ONE DOES THE WORK.', 'THREE GET THE MUG.'), team, 0xf4e3b0, 0xe0a860); poster('off_hang', 'HANG IN THERE', ('ONLY 31 YEARS', 'UNTIL RETIREMENT.'), rope, 0x6fc0d6, 0x2f7f9a)
    def sheet(a):                                                                 # endless spreadsheet
        a.rect(0, 0, 640, 400, W); a.rect(0, 0, 640, 36, 0x3f7f3a); a.text('FINAL_final_v9_REAL.sheet', 14, 19, 20, W, al='l'); rnd = random.Random(8); [a.rect(0, 36, 640, 62, 0xe4e8ea)]
        for i in range(8): x = 60 + 73 * i; a.line([(x, 36), (x, 400)], 0xc9d0d4, 1); a.text(chr(65 + i), x + 36, 50, 18, 0x555555)
        for j in range(13):
            y = 62 + 26 * j; a.line([(0, y), (640, y)], 0xc9d0d4, 1); a.text(str(j + 1), 30, y + 13, 16, 0x555555)
            for i in range(8): v = rnd.random(); c = (0xffffff, 0xd9f0b0, 0xffd0c8)[0 if v < .7 else 1 if v < .87 else 2]; v >= .7 and a.rect(60 + 73 * i + 1, y + 1, 132 + 73 * i, y + 25, c); a.text(rnd.choice(('0', '0', '12', '404', '7', 'NO', '#REF!', '-3', '1,000', 'WHY')), 128 + 73 * i, y + 13, 16, 0x333333, 60, al='r')
        a.rect(206, 166, 280, 192, None, 0, 0x3f7f3a, 3)
    board('scr_sheet', 640, 400, 0, sheet)
    def graph(a):                                                                 # the meeting room screen
        a.rect(0, 0, 960, 540, 0x10161c); a.text('Q4 RESULTS', 50, 56, 52, W, al='l'); a.text('(DO NOT SHOW CLIENTS)', 910, 56, 28, 0xff8a7a, al='r'); [a.line([(80, 130 + 66 * i), (900, 130 + 66 * i)], 0x26323c, 2) for i in range(6)]; P = [(80, 170), (190, 150), (300, 200), (410, 190), (520, 280), (630, 300), (740, 420), (850, 450)]; a.poly(P + [(850, 470), (80, 470)], 0x2c4412); a.line(P, L, 9); [a.oval(x, y, 10, None, W) for x, y in P]; a.line([(850, 450), (930, 520)], 0xff5a4a, 9); a.text('"MOMENTUM"', 640, 230, 46, 0xffd23f)
    board('scr_graph', 960, 540, 0, graph)
    def mail(a): a.rect(0, 0, 640, 400, 0xf4f6f7); a.rect(0, 0, 640, 40, D); a.text('INBOX (4,812)', 16, 21, 22, W, al='l'); [(a.rect(10, 50 + 49 * i, 630, 94 + 49 * i, W if i % 2 else 0xeaf4d2, 6), a.oval(36, 72 + 49 * i, 13, None, (0xe63946, 0x3a86c8, 0xffb703, 0x2a9d8f, 0x6a4c93, 0xe63946, 0x3a86c8)[i]), a.text(n, 62, 72 + 49 * i, 20, K, 130, al='l'), a.text(t, 208, 72 + 49 * i, 20, 0x444444, 410, al='l')) for i, (n, t) in enumerate((('BOSS', 'QUICK QUESTION (41 PAGES)'), ('BOSS', 'RE: QUICK QUESTION'), ('HR', 'WHO ATE THE CAKE'), ('HR', 'WE KNOW WHO ATE THE CAKE'), ('BIX', 'IT WAS NOT ME (CAKE)'), ('BOSS', 'MEETING ABOUT MEETINGS'), ('PRINTER', 'HELP')))]
    board('scr_mail', 640, 400, 0, mail)
    def game(a): a.rect(0, 0, 640, 400, 0x1d6b3a); [(a.rect(24 + 86 * i, 24, 96 + 86 * i, 124, 0xffffff if i in (0, 3, 4) else 0x2a4ac0, 8, 0x0f3a20, 2)) for i in range(7)]; [a.rect(24 + 86 * i, 150 + 20 * j, 96 + 86 * i, 250 + 20 * j, W if j == i % 5 else 0x2a4ac0, 8, 0x0f3a20, 2) for i in range(7) for j in range(i % 5 + 1)]; [a.text(t, 60 + 86 * i, 200 + 20 * (i % 5), 38, c) for i, (t, c) in enumerate((('K', K), ('7', 0xd42a2a), ('Q', K), ('3', 0xd42a2a), ('9', K), ('A', 0xd42a2a), ('5', K)))]
    board('scr_cards', 640, 400, 0, game)
    def days(a): a.rect(0, 0, 800, 480, L); a.rect(16, 16, 784, 464, None, 18, D, 7); a.text('DAYS SINCE THE', 400, 84, 58, D); a.text('LAST USELESS MEETING', 400, 150, 54, D, 720); a.rect(290, 196, 510, 420, D, 16); a.text('0', 400, 308, 200, W)
    board('off_days', 800, 480, 0, days)
    def org(a):
        a.text('ORG CHART', 450, 54, 56, D); bx = lambda x, y, t, c, w=92: (a.rect(x - w, y - 28, x + w, y + 28, c, 8, D, 3), a.text(t, x, y, 25, D, 2 * w - 14)); a.line([(450, 130), (450, 520)], D, 4); [a.line([(140 + 206 * i, 210), (140 + 206 * i, 262)], D, 4) for i in range(4)]; a.line([(140, 210), (758, 210)], D, 4); a.line([(450, 340), (450, 520)], W, 8); bx(450, 130, 'THE BOSS', L, 120); [bx(140 + 206 * i, 262, t, G) for i, t in enumerate(('MANAGER', 'MANAGER', 'MANAGER', 'MANAGER'))]; [bx(140 + 206 * i, 362, t, G) for i, t in enumerate(('VICE MGR', 'SUB MGR', 'CO-MGR', 'MGR MGR'))]; [a.line([(140 + 206 * i, 290), (140 + 206 * i, 334)], D, 4) for i in range(4)]; [a.line([(140 + 206 * i, 390), (450, 490)], D, 3) for i in range(4)]; bx(450, 516, 'BRUTUS (WORKS)', 0xffd23f, 150)
    board('off_org', 900, 580, W, org)
    def bossp(a): a.grad(0, 0, 640, 800, 0x4a5a3a, 0x1c2414); a.rect(120, 540, 520, 800, 0x3a4250, 50); a.poly([(270, 540), (370, 540), (320, 690)], W); a.poly([(300, 560), (340, 560), (350, 690), (320, 740), (290, 690)], L); head(a, 320, 370, 130, **BOSS); a.rect(430, 560, 600, 700, W, 14); a.text('#1', 515, 610, 60, 0xe63946); a.text('BOSS', 515, 664, 40, K)
    board('off_boss', 640, 800, 0, bossp)
    def notes(a):                                                                 # whiteboard of the meeting
        a.rect(0, 0, 1400, 640, 0xfbfcfd); a.text('BRAINSTORM', 60, 66, 62, 0x2457a6, al='l'); a.text('NO BAD IDEAS', 1340, 66, 40, 0xd42a2a, al='r'); a.oval(330, 330, 120, 70, None, 0x2457a6, 6); a.text('MONEY', 330, 330, 52, 0x2457a6); [a.line([(330 + 120 * math.cos(q), 330 + 74 * math.sin(q)), (330 + 215 * math.cos(q), 330 + 170 * math.sin(q))], 0x2457a6, 5) for q in (.5, 1.9, 3.5, 5.2)]
        [a.text(t, x, y, 34, c) for t, x, y, c in (('GET IT', 560, 430, K), ('KEEP IT', 230, 520, K), ('HOW??', 110, 238, 0xd42a2a), ('ASK BIX', 452, 156, K))]; a.line([(500, 162), (404, 150)], 0xd42a2a, 6); a.text('PLAN', 980, 166, 56, 0x2a8a3a); [a.text(t, 740, 236 + 66 * i, 42, K, 600, al='l') for i, t in enumerate(('1. HAVE A MEETING', '2. ???', '3. ANOTHER MEETING', '4. LUNCH', '5. PROFIT (LUNCH)'))]; a.oval(860, 434, 170, 34, None, 0xd42a2a, 5)
    board('off_white', 1400, 640, 0, notes)
    def eom(a): a.rect(0, 0, 600, 760, L); a.text('EMPLOYEE', 300, 70, 70, D); a.text('OF THE MONTH', 300, 130, 52, D); a.rect(110, 180, 490, 600, W); bust(a, 300, 350, 98, 0xc23b3b, **BRUTUS); a.rect(0, 600, 600, 760, L); a.rect(110, 560, 490, 620, D); a.text('BRUTUS', 300, 592, 44, W); a.text('CARRIED THE TEAM', 300, 668, 40, D, 520); a.text('(LITERALLY. TO THE 3RD FLOOR.)', 300, 712, 26, D, 520)
    board('off_month', 600, 760, 0, eom)
    def copy_(a): a.rect(0, 0, 320, 200, 0x101820); a.text('PC LOAD CHEESE', 160, 60, 34, 0xffd23f, 290); a.rect(24, 100, 150, 170, 0x2a9d4a, 10); a.text('OK', 87, 135, 38, W); a.rect(170, 100, 296, 170, 0xc8402a, 10); a.text('WHY', 233, 135, 38, W)
    board('scr_copier', 320, 200, 0, copy_)
    def flyer(a):                                                                 # what comes out of the copier, eight hundred times
        a.rect(0, 0, 600, 800, 0xffffff); a.rect(16, 16, 584, 784, None, 0, K, 7); a.text('LOST', 300, 104, 150, 0xd42a2a, 520); a.oval(300, 320, 180, 62, 0xe0a758); a.rect(120, 320, 480, 350, 0x6ab04a, 10); a.rect(110, 346, 490, 376, 0xe2574c, 10); a.rect(116, 372, 484, 396, 0xffd23f, 6); a.rect(120, 392, 480, 446, 0xd2963f, 24); [a.oval(210 + 60 * i, 292 - 8 * (i % 2), 9, 5, 0xfff0cc) for i in range(4)]
        a.text('ONE SANDWICH', 300, 520, 66, K, 520); a.text('LAST SEEN: NEAR BIX', 300, 596, 42, K, 520); a.rect(50, 640, 550, 750, K, 10); a.text('REWARD: HALF OF IT', 300, 696, 48, W, 460)
    board('off_flyer', 600, 800, W, flyer)
    def punch(a): a.rect(0, 0, 780, 600, L); a.rect(18, 18, 762, 582, None, 0, D, 8); a.text('PLEASE DO NOT', 390, 120, 92, D, 660); a.text('PUNCH', 390, 270, 190, 0xc8402a, 660); a.text('THE COPIER', 390, 420, 104, D, 660); a.text('IT REMEMBERS.', 390, 524, 54, D, 660)
    board('off_punch', 780, 600, 0, punch)
    def door(a): a.rect(0, 0, 700, 260, D); a.text('SYNERGY & SONS', 350, 90, 74, L, 640); a.text('WE DO THINGS. FOR MONEY.', 350, 184, 36, W, 640)
    board('off_logo', 700, 260, 0, door)


def granny():
    P_, C, G = 0xd98aa0, 0xfaf1dc, 0x6f9a72
    def stitch(img, w, h, L1, cols, extra=None):
        def f(a):
            rnd = random.Random(w); a.rect(0, 0, w, h, 0xf7efdc); [a.line([(x, 0), (x, h)], 0xefe4cb, 1) for x in range(0, w, 6)]; [a.line([(0, y), (w, y)], 0xefe4cb, 1) for y in range(0, h, 6)]
            for i in range(int((w - 60) / 26)): x = 34 + 26 * i; [(a.line([(x - 7, y - 7), (x + 7, y + 7)], cols[(i + q) % len(cols)], 4), a.line([(x - 7, y + 7), (x + 7, y - 7)], cols[(i + q) % len(cols)], 4)) for q, y in enumerate((26, h - 26))]
            for i in range(int((h - 100) / 26)): y = 58 + 26 * i; [(a.line([(x - 7, y - 7), (x + 7, y + 7)], cols[(i + q) % len(cols)], 4), a.line([(x - 7, y + 7), (x + 7, y - 7)], cols[(i + q) % len(cols)], 4)) for q, x in enumerate((26, w - 26))]
            for t, y, s, c in L1: a.text(t, w / 2, y, s, c, w - 110)
            extra and extra(a)
        board(img, w, h, 0, f)
    fl = lambda a, x, y, s, c: ([a.oval(x + s * .6 * math.cos(q), y + s * .6 * math.sin(q), s * .42, None, c) for q in (0, 1.257, 2.51, 3.77, 5.03)], a.oval(x, y, s * .34, None, 0xffd23f))
    stitch('gra_stitch1', 620, 460, (('HOME SWEET HOME', 110, 62, 0x9c3a55), ('WIPE YOUR FEET', 330, 48, 0x4a6f4e), ('I SAW THAT', 386, 40, 0x9c3a55)), (P_, G, 0xd9a441), lambda a: [fl(a, 180 + 130 * i, 216, 38, (P_, 0x8fb2d8, 0xe89a5a)[i]) for i in range(3)])
    stitch('gra_stitch2', 520, 520, (('EAT', 130, 110, 0x4a6f4e), ('SOMETHING', 230, 64, 0x9c3a55), ('YOU ARE', 350, 48, 0x4a6f4e), ('SKIN & BONES', 412, 52, 0x9c3a55)), (G, P_, 0x8fb2d8))
    def photo(img, fn, tone=True, w=420, h=520): board(img, w, h, 0xd9c7a4 if tone else 0xbcd8ea, fn)
    def wed(a): a.grad(0, 0, 420, 520, 0xcbb48c, 0x9c835c); a.rect(60, 300, 200, 520, 0x3a2f22, 30); a.poly([(200, 520), (400, 520), (330, 300), (250, 300)], 0xf4ead2); head(a, 132, 210, 62, skin=0xd9bd94, hair=0x3a2a1a, mus=True); head(a, 290, 220, 56, skin=0xe4cba4, hair=0x5a4630); a.oval(210, 400, 34, None, 0xf2e2bc); a.text('1961', 370, 494, 30, 0x4a3a22)
    def baby(a): a.rect(0, 0, 420, 520, 0xf6dbe2); a.rect(40, 340, 380, 520, 0xffffff, 50); a.rect(110, 260, 310, 470, 0x7fb3e0, 40); head(a, 210, 190, 88, **dict(BRUTUS, hair=None)); barbell(a, 210, 400, 120, 0xffd23f); a.text('BRUTUS, 3 WEEKS', 210, 496, 30, 0x7a3a4a, 380)
    def bixy(a): a.rect(0, 0, 420, 520, 0xbfe0c4); bust(a, 210, 250, 92, 0x4a7ab0, **dict(BIX, mood='flat')); a.rect(0, 430, 420, 520, 0xffffff); a.text('BIX: OWES ME $12', 210, 474, 36, 0xc8402a, 380)
    def cat(a): a.grad(0, 0, 420, 520, 0x7a5a8a, 0x3a2a4a); a.oval(210, 380, 130, 150, 0xe89a4a); a.oval(210, 210, 100, 88, 0xe89a4a); [a.poly([(210 + s * 92, 180), (210 + s * 70, 80), (210 + s * 22, 134)], 0xe89a4a) for s in (-1, 1)]; [a.oval(210 + s * 38, 200, 16, 20, 0xd8f06a) for s in (-1, 1)]; [a.oval(210 + s * 38, 200, 5, 16, K) for s in (-1, 1)]; a.poly([(198, 236), (222, 236), (210, 250)], 0xd96a7a); [a.line([(210 + s * 30, 244 + 10 * k), (210 + s * 120, 232 + 20 * k)], W, 3) for s in (-1, 1) for k in range(3)]; a.rect(60, 460, 360, 510, 0xd9b45a, 6); a.text('SIR FLUFFINGTON', 210, 485, 30, 0x3a2a10, 280)
    def gang(a): a.rect(0, 0, 420, 520, 0x9ed0ec); a.rect(0, 360, 420, 520, 0x86c06a); [a.rect(x - 60, 300, x + 60, 520, c, 24) for x, c in ((110, 0xc23b3b), (310, 0x4a7ab0))]; head(a, 110, 200, 70, **BRUTUS); head(a, 310, 260, 50, **BIX); head(a, 210, 330, 50, **dict(VO)); a.rect(160, 392, 260, 520, 0x7a5aa6, 20)
    for n, f, t in (('gra_wed', wed, True), ('gra_baby', baby, False), ('gra_bix', bixy, False), ('gra_cat', cat, True), ('gra_gang', gang, False)): photo(n, f, t)
    def soap(a):                                                                  # her afternoon show
        a.grad(0, 0, 640, 420, 0x7a2a4a, 0x2a1020); [a.rect(x, 0, x + 22, 420, 0x8c3454) for x in range(0, 640, 60)]; a.rect(70, 260, 270, 420, 0x1f2430, 30); a.rect(380, 280, 570, 420, 0xe0c060, 30); head(a, 170, 180, 72, skin=0xe8b890, hair=0x2a1a10, brow=.12, mood='flat'); head(a, 475, 200, 66, skin=0xf2cba8, hair=0xd9a030, mood='sad'); a.rect(0, 350, 640, 420, 0x14080e); a.text('"THE CAKE... WAS YOURS?"', 320, 386, 34, 0xffe9a0, 600); a.text('LOVE & GRAVY', 320, 28, 28, 0xffd9e6, 600)
    board('tv_soap', 640, 420, 0, soap)
    def cal(a): a.rect(0, 0, 500, 250, 0xf2c6d2); fl(a, 130, 120, 60, P_); fl(a, 260, 140, 70, 0xe89a5a); fl(a, 390, 110, 56, 0x8fb2d8); a.text('DECEMBER', 250, 280, 46, 0x9c3a55); [a.rect(26 + 65 * (i % 7), 310 + 62 * (i // 7), 84 + 65 * (i % 7), 366 + 62 * (i // 7), 0xfffdf6, 4, 0xe4cfc0, 2) for i in range(28)]; [a.text(str(i + 1), 40 + 65 * (i % 7), 324 + 62 * (i // 7), 17, 0x7a6a5a) for i in range(28)]; [a.text(t, 55 + 65 * (i % 7), 346 + 62 * (i // 7), 19, c, 54) for i, t, c in ((2, 'BINGO', 0xc8402a), (5, 'BAKE', 0x4a6f4e), (9, 'BINGO', 0xc8402a), (12, 'NAP', 0x4a6f4e), (16, 'BINGO', 0xc8402a), (18, 'JUDO', 0x2457a6), (20, 'BOYS', 0x9c3a55), (23, 'BINGO', 0xc8402a), (24, 'PIE', 0x9c3a55))]
    board('gra_cal', 500, 570, 0xfffaf0, cal)
    def rec(a): [a.line([(0, 84 + 40 * i), (500, 84 + 40 * i)], 0xb9d4e6, 2) for i in range(7)]; a.line([(0, 60), (500, 60)], 0xe08a8a, 3); a.text("GRANDMA'S COOKIES", 250, 32, 36, 0x9c3a55, 460); [a.text(t, 30, 78 + 40 * i, 26, 0x2a3a6a, 440, al='l') for i, t in enumerate(('BUTTER (ALL OF IT)', 'SUGAR (YES)', 'FLOUR', 'LOVE, 1 CUP', 'SECRET: ASK MY LAWYER', 'BAKE UNTIL BIX ARRIVES'))]
    board('gra_recipe', 500, 330, 0xfffdf2, rec)
    def mag(a): a.rect(0, 0, 340, 440, G); a.text('KNIT', 170, 50, 74, W); a.text('OR ELSE', 170, 104, 40, 0xffe28a); a.oval(170, 250, 96, None, P_); [a.arc(170, 250, 96 - 14 * k, 60 + 6 * k, 20 * k, 180 + 20 * k, 0xb8607a, 5) for k in range(6)]; a.line([(60, 160), (250, 360)], 0xd9d9d9, 9); a.line([(280, 160), (90, 360)], 0xd9d9d9, 9); a.text('27 SCARVES HE WILL HATE', 170, 406, 24, W, 310)
    board('gra_mag', 340, 440, 0, mag)
    def lands(a): a.grad(0, 0, 800, 560, 0xf6d7a0, 0xbfd8d0); a.oval(200, 520, 420, 220, 0x7fa870); a.oval(640, 540, 380, 200, 0x5f8f62); a.rect(520, 300, 640, 400, 0xf2e6d0); a.poly([(500, 300), (660, 300), (580, 230)], 0xa84a3a); a.rect(566, 340, 596, 400, 0x5a3a24); [(a.rect(150 + 90 * i, 300 + 20 * (i % 2), 162 + 90 * i, 380, 0x6a4a30), a.oval(156 + 90 * i, 280 + 20 * (i % 2), 44, 52, 0x4f8a50)) for i in range(4)]
    board('gra_land', 800, 560, 0, lands)


def main(): hospital(); school(); office(); granny()


if __name__ == '__main__': main()
