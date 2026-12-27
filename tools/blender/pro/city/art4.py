"""Printed matter and screens of the fourth wave: bakery, cinema, theatre, mall, park. python3 -m city.art4 [bakery ...]"""
import math, random, sys
from .art import *
from .art import A, rgb, mixc, board, bust, head, prices, slice_, barbell, BIX, BRUTUS, TONY, VO, SIND, SS
W, K = 0xffffff, 0x15161a
CONF = dict(skin=0xf0c39c, hair=0x4a2f1c, hat='chef', mus=True)


def cakep(a, x, y, s, c, top=0xe0304a, base=0xf6dcb0):
    """Small cake picture: two layers, drips, a cherry."""
    a.rect(x - s, y - s * .1, x + s, y + s * .75, base, s * .1); a.rect(x - s, y + s * .28, x + s, y + s * .4, c); a.rect(x - s, y - s * .3, x + s, y + s * .06, c, s * .14); [a.rect(x + s * (-.95 + .33 * i), y - s * .1, x + s * (-.95 + .33 * i) + s * .24, y + s * (.18 + .13 * (i % 2)), c, s * .12) for i in range(6)]; a.oval(x, y - s * .42, s * .17, None, top); a.oval(x - s * .06, y - s * .48, s * .05, None, W); a.oval(x, y + s * .8, s * 1.25, s * .1, 0xd9dee4)


def loafp(a, x, y, s, c=0xc98338): a.oval(x, y, s, s * .5, mixc(rgb(c), (60, 25, 5), .35)); a.oval(x, y - s * .05, s * .96, s * .45, c); [a.line([(x + s * (.45 * i) - s * .12, y + s * .2), (x + s * (.45 * i) + s * .12, y - s * .3)], 0xf6e0b4, s * .09) for i in (-1, 0, 1)]


def cup(a, x, y, s, c): a.poly([(x - s * .7, y - s * .5), (x + s * .7, y - s * .5), (x + s * .5, y + s * .7), (x - s * .5, y + s * .7)], c); a.arc(x + s * .72, y, s * .3, s * .3, -80, 100, c, s * .14); a.oval(x, y - s * .5, s * .7, s * .18, W); a.oval(x, y - s * .5, s * .58, s * .13, 0x5a3318); [a.arc(x + s * .3 * i, y - s * .95, s * .12, s * .28, 90, 270, W, s * .07) for i in (-1, 0, 1)]


def bakery():
    C, B1, B2, P_, D = 0xfff4de, 0xa9d5ee, 0x2f6f95, 0xf08fb0, 0x4a2d1a
    def chalk(a, w, h): a.rect(0, 0, w, h, 0x23272b); rnd = random.Random(w + h); [a.oval(rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(30, 120), rnd.uniform(6, 22), 0x282d31) for _ in range(40)]; a.rect(18, 18, w - 18, h - 18, None, 14, 0xe8e4d8, 4)
    def menu(a):
        chalk(a, 900, 640); a.text('COFFEE', 450, 86, 104, C); cup(a, 150, 96, 44, B1); cup(a, 750, 96, 44, P_)
        prices(a, 60, 190, 780, (('ESPRESSO (TINY)', '$2'), ('LATTE (TALL)', '$4'), ('CAPPUCCINO (FOAMY)', '$4'), ('DECAF (WHY)', '$3'), ('PROTEIN LATTE XXXL', '$19'), ('WATER (WET)', '$1')), 47, C, 0xffd98a, 69); a.text('NO, WE DO NOT ACCEPT IOUs. BIX.', 450, 596, 34, P_, 800)
    board('bak_menu', 900, 640, 0, menu)
    def bread(a):
        chalk(a, 900, 640); a.text('BREAD & CAKE', 450, 86, 92, C, 560); loafp(a, 98, 92, 54); cakep(a, 806, 92, 38, P_)
        prices(a, 60, 190, 780, (('CROISSANT', '$3'), ('SOURDOUGH (GRUMPY)', '$6'), ('BAGUETTE / SWORD', '$4'), ('CUPCAKE', '$3'), ('SLICE OF CAKE', '$5'), ('WHOLE CAKE, ONE FORK', '$30')), 47, C, 0xffd98a, 69); a.text('SMELLING IS FREE. TOUCHING IS $3.', 450, 596, 34, B1, 800)
    board('bak_bread', 900, 640, 0, bread)
    def spec(a): chalk(a, 560, 760); a.text("TODAY'S", 280, 90, 76, B1); a.text('SPECIAL', 280, 170, 88, C, 470); cakep(a, 280, 340, 110, P_); a.text('CAKE', 280, 510, 92, 0xffd98a); a.text('(SAME AS', 280, 600, 54, C); a.text('YESTERDAY)', 280, 664, 54, C)
    board('bak_special', 560, 760, 0, spec)
    T = (('CROISSANT', '$3'), ('CHOC. BOMB', '$6'), ('BERRY TART', '$5'), ('CUPCAKE', '$3'), ('ECLAIR', '$4'), ('MACARON', '$2'), ('LEMON CLOUD', '$5'), ('RED VELVET', '$6'), ('DONUT', '$2'), ('CARROT CAKE', 'HEALTHY!'), ('SOURDOUGH', '$6'), ('BAGUETTE', '$4'), ('BUNS OF STEEL', '$4'), ('RYE, SADLY', '$5'), ('DAY-OLD', '$1'), ('DO NOT LICK', 'GLASS'))
    def tags(a):
        for i, (n, p) in enumerate(T): x, y = 256 * (i % 4), 160 * (i // 4); a.rect(x, y, x + 256, y + 160, C); a.rect(x + 8, y + 8, x + 248, y + 152, None, 10, (B2, P_)[(i + i // 4) % 2], 5); a.text(n, x + 128, y + 54, 38, D, 222); a.text(p, x + 128, y + 108, 58, (B2, 0xc23b62)[(i + i // 4) % 2], 220)
    board('bak_tags', 1024, 640, C, tags)
    def logo(a, x, y, k): a.oval(x, y, 150 * k, None, B1); a.oval(x, y, 138 * k, None, W); cakep(a, x, y - 20 * k, 62 * k, P_); a.text('SWEET CRUMBS', x, y + 84 * k, 30 * k, B2, 210 * k)
    board('bak_bag', 400, 520, 0xe6cfa8, lambda a: (logo(a, 200, 220, 1.05), a.text('CONTAINS: HAPPINESS', 200, 430, 28, D, 340), a.text('AND BUTTER', 200, 466, 28, D)))
    board('bak_box', 500, 500, W, lambda a: ([a.rect(500 / 12 * i, 0, 500 / 12 * i + 21, 500, 0xd9edf8) for i in range(12)], logo(a, 250, 250, 1.35)))
    def p1(a): a.rect(0, 0, 600, 850, B1); a.rays(300, 430, 700, 0xbfe2f4, 16); bust(a, 300, 380, 118, W, **CONF); a.text('BAKE', 300, 90, 130, B2); a.text('MY DAY', 300, 720, 120, B2, 520); a.text('EST. 5 A.M. EVERY SINGLE DAY', 300, 805, 30, D, 520)
    board('bak_p1', 600, 850, 0, p1)
    def p2(a): a.rect(0, 0, 600, 850, 0xf9d3df); a.halft(0, 300, 600, 850, 0xf4b6c9, 26, 6); cakep(a, 300, 420, 170, 0x5a3018); a.text('DIETS', 300, 100, 124, 0x8a2a4a); a.text('START MONDAY', 300, 190, 62, 0x8a2a4a, 520); a.rect(60, 660, 540, 790, W, 20); a.text('CLOSED MONDAYS', 300, 725, 50, 0x8a2a4a, 440)
    board('bak_p2', 600, 850, 0, p2)
    def order(a): a.rect(0, 0, 420, 560, W); a.text('CAKE ORDER #88', 210, 44, 42, B2, 380); a.line([(20, 76), (400, 76)], B2, 4); [a.text(t, 24, 116 + 50 * i, 32, D, 372, al='l') for i, t in enumerate(('FOR: BRUTUS', 'SIZE: YES', 'LAYERS: 4... 5... 6', 'FLAVOR: PROTEIN', 'CANDLES: 1 (BIG)', 'WRITE ON TOP:', '"HAPPY LEG DAY"', 'PAID BY: BIX (LOL)'))]; a.rect(24, 506, 396, 540, 0xf9d3df, 8); a.text('DUE: 10 MIN AGO', 210, 523, 28, 0xc23b62)
    board('bak_order', 420, 560, 0, order, .6, 3)
    def rule(a): a.rect(0, 0, 700, 420, B2); a.rect(14, 14, 686, 406, None, 18, W, 5); a.text('PLEASE DO NOT', 350, 100, 70, W, 600); a.text('LICK THE GLASS', 350, 190, 78, 0xffd98a, 610); a.text('(AGAIN)', 350, 270, 56, W); a.text('CAKE CAM IS WATCHING', 350, 356, 36, B1)
    board('bak_rule', 700, 420, 0, rule)


def popc(a, x, y, s, red=0xd42a2a):
    """Striped popcorn bucket."""
    rnd = random.Random(int(x + y)); [a.oval(x + rnd.uniform(-.85, .85) * s, y - s * .62 + rnd.uniform(-.34, .18) * s, s * .2, None, rnd.choice((0xfff3cf, 0xffe39a, 0xfffaf0))) for _ in range(46)]
    for i in range(7): u0, u1 = -1 + 2 * i / 7, -1 + 2 * (i + 1) / 7; a.poly([(x + u0 * s * .95, y - s * .5), (x + u1 * s * .95, y - s * .5), (x + u1 * s * .7, y + s), (x + u0 * s * .7, y + s)], (red, W)[i % 2])


def glorp(a, x, y, s):
    a.oval(x, y, s, s * 1.12, 0x7a3fa8); [(a.oval(x + q * s * .42, y - s * .35, s * .27, None, W), a.oval(x + q * s * .42 + s * .03, y - s * .33, s * .11, None, K)) for q in (-1, 0, 1)]; a.d.chord((*a.p(x - s * .6, y - s * .1), *a.p(x + s * .6, y + s * .72)), 0, 180, fill=(52, 8, 36)); [a.poly([(x + s * (-.5 + .17 * i), y + s * .31), (x + s * (-.38 + .17 * i), y + s * .31), (x + s * (-.44 + .17 * i), y + s * .46)], W) for i in range(7)]


def cinema():
    N, G, R_ = 0x14183a, 0xe8b84a, 0x8a1626
    def carpet(a):
        rnd = random.Random(12); a.rect(0, 0, 512, 512, 0x2a0f2e); C = (0xd23a5a, 0xe8a83a, 0x2f9aa8, 0x7a4fc0, 0xe86a2a)
        def put(f, x, y, r): [f(x + i * 512, y + j * 512) for i in (-1, 0, 1) for j in (-1, 0, 1)]
        for i in range(17):
            x, y, c = rnd.uniform(0, 512), rnd.uniform(0, 512), C[i % 5]; k = i % 4; q = rnd.uniform(0, 90)
            put((lambda u, v: a.star(u, v, 30, c, 5, .45, q)) if k == 0 else (lambda u, v: a.arc(u, v, 40, 40, q, q + 210, c, 9)) if k == 1 else (lambda u, v: a.line([(u - 40 + 16 * t, v + (12 if t % 2 else -12)) for t in range(6)], c, 8)) if k == 2 else (lambda u, v: a.poly([(u, v - 24), (u + 24, v + 18), (u - 24, v + 18)], c)), x, y, 40)
        for _ in range(60): x, y, c = rnd.uniform(0, 512), rnd.uniform(0, 512), rnd.choice(C); put(lambda u, v: a.oval(u, v, 4, None, c), x, y, 4)
    board('cin_carpet', 512, 512, 0, carpet)
    def screen(a):                                                               # the scene that runs: Glorp towers over the town while Max checks his lunch
        a.grad(0, 0, 1410, 600, 0x2a1050, 0xff8a4a); a.oval(1060, 300, 190, None, 0xffd98a); rnd = random.Random(8)
        for i in range(24): x = 60 * i - 10; h = rnd.uniform(90, 230); a.rect(x, 600 - h, x + 56, 600, mixc(rgb(0x1a1030), rgb(0x4a2050), rnd.random() * .5)); [a.rect(x + 10 + 16 * u, 612 - h + 24 * v, x + 18 + 16 * u, 624 - h + 24 * v, 0xffd070) for u in range(3) for v in range(int(h / 24) - 1) if rnd.random() < .45]
        glorp(a, 1010, 300, 215); bust(a, 330, 290, 120, 0x2f3a2a, skin=0xe0a070, hair=0x17120f, band=0xd42a2a, brow=.16, mood='flat'); a.rect(0, 0, 1410, 46, 0x050308); a.rect(0, 554, 1410, 600, 0x050308); a.text('"GLORP. YOU ATE MY LUNCH."', 705, 526, 40, 0xffe46a, out=0x15161a, ow=4)
    board('cin_screen', 1410, 600, 0, screen)
    def menu(t, rows, pic):
        def f(a): a.grad(0, 0, 800, 520, 0x2a0a14, 0x5a1020); a.rect(14, 14, 786, 506, None, 16, G, 6); a.text(t, 400, 74, 74, G, 560); pic(a); prices(a, 56, 170, 688, rows, 42, W, 0xffd98a, 66)
        return f
    board('cin_menu1', 800, 520, 0, menu('POPCORN', (('SMALL (HUGE)', '$9'), ('MEDIUM (BATHTUB)', '$12'), ('LARGE (NEEDS 2 SEATS)', '$18'), ('BUTTER', '$2'), ('MORE BUTTER', 'WAIVER')), lambda a: (popc(a, 96, 82, 38), popc(a, 704, 82, 38))))
    cu = lambda a, x: (a.poly([(x - 28, 42), (x + 28, 42), (x + 20, 112), (x - 20, 112)], 0xd42a2a), a.rect(x - 32, 34, x + 32, 46, W, 4), a.line([(x + 4, 36), (x + 16, 6)], W, 6))
    board('cin_menu2', 800, 520, 0, menu('DRINKS', (('FIZZ (1 GALLON)', '$8'), ('FIZZ (POND)', '$11'), ('ICE WITH SOME FIZZ', '$7'), ('SLUSH, BLUE FLAVOR', '$6'), ('STRAW', '1 PER FAMILY')), lambda a: (cu(a, 96), cu(a, 704))))
    board('cin_menu3', 800, 520, 0, menu('COMBOS', (('DATE NIGHT', '$34'), ('DATE NIGHT, SOLO', '$34'), ('HOT DOG & REGRET', '$13'), ('NACHOS (LOUD)', '$12'), ('BRUTUS SPECIAL', 'EMPTY SHELF')), lambda a: [a.star(x, 76, 36, G) for x in (96, 704)]))
    def ad(a): a.rect(0, 0, 900, 380, N); a.rays(450, 190, 620, 0x1e2450, 18); a.text('PLEASE SILENCE', 450, 90, 76, W); a.text('YOUR PHONE', 450, 180, 104, G); a.text('AND YOUR FRIEND BIX', 450, 290, 60, 0xff7ab0, 800)
    board('cin_ad', 900, 380, 0, ad)
    def rules(a): a.rect(0, 0, 600, 850, N); a.rect(16, 16, 584, 834, None, 14, G, 6); a.text('HOUSE RULES', 300, 90, 70, G, 520); [a.text(f'{i + 1}. {t}', 56, 200 + 92 * i, 40, W, 500, al='l') for i, t in enumerate(('NO TALKING', 'NO SPOILERS', 'NO SOUP', 'ONE SEAT PER BUTT', '(BRUTUS: TWO)', 'NO THROWING BIX'))]; a.text('ENJOY THE SILENCE', 300, 790, 34, 0xff7ab0, 500)
    board('cin_rules', 600, 850, 0, rules)
    def bucket(a): [a.rect(1024 / 16 * i, 0, 1024 / 16 * (i + 1), 512, (0xd42a2a, 0xfff8ec)[i % 2]) for i in range(16)]; [(a.oval(x, 256, 150, 112, 0xffd23f), a.oval(x, 256, 138, 100, 0xb3141f), a.text('POP!', x, 236, 104, W, 230), a.text('CORN', x, 310, 46, 0xffd23f)) for x in (256, 768)]
    board('cin_bucket', 1024, 512, 0, bucket)
    def stub(a): a.rect(0, 0, 300, 140, 0xf2b84a); a.rect(8, 8, 292, 132, None, 8, 0x5a1020, 4); a.text('ADMIT ONE', 150, 46, 42, 0x5a1020, 250); a.text('(ONE. BIX.)', 150, 94, 32, 0x5a1020, 250)
    board('cin_stub', 300, 140, 0, stub)
    def claw(a): a.rect(0, 0, 700, 200, 0xff4fa0); a.halft(0, 60, 700, 200, 0xe03a8a, 18, 5); a.text('THE CLAW', 350, 74, 92, W, out=0x5a1040, ow=6); a.text('IT HAS NEVER GRABBED ANYTHING', 350, 154, 32, 0xffe46a, 620)
    board('cin_claw', 700, 200, 0, claw)
    def slot(a): a.rect(0, 0, 900, 220, 0x0a0a0c); a.text('NOW SHOWING', 450, 44, 40, 0xff5a3a); a.text('GLORP 3-D ....... 7:00', 450, 104, 52, 0xffb23a, 820); a.text('THE SAME, LOUDER .. 9:15', 450, 170, 52, 0xffb23a, 820)
    board('cin_times', 900, 220, 0, slot)


def theatre():
    G, R_, C = 0xe8b84a, 0x7a1424, 0xf6ead0
    def back(a):                                                                 # painted cloth: moonlit garden, clearly brush work
        a.grad(0, 0, 1300, 650, 0x16245a, 0x6a5aa8); rnd = random.Random(6); [a.star(rnd.uniform(0, 1300), rnd.uniform(0, 330), rnd.uniform(3, 9), 0xfff3c0, 4, .35) for _ in range(70)]; [a.oval(700 + 34 * k, 150 + 8 * (k % 3), 40, 15, 0x4a52a0) for k in range(7)]
        for c, y, h in ((0x2f3f7a, 400, 60), (0x26406a, 460, 50), (0x1d4a50, 520, 44)): a.poly([(0, 650), *[(x, y + h * math.sin(x * .011 + y) + rnd.uniform(-8, 8)) for x in range(0, 1301, 26)], (1300, 650)], c)
        for x, h in ((90, 250), (210, 190), (1130, 220), (1240, 280)): a.poly([(x - 34, 560), (x + 34, 560), (x, 560 - h)], 0x123a34); a.poly([(x, 560 - h), (x + 34, 560), (x + 8, 560)], 0x1b5548)
        for i in range(26): x = 30 + 50 * i; a.oval(x, 600 + 14 * (i % 2), 42, 30, (0x1f6a4a, 0x2a7a4a)[i % 2]); [a.oval(x + rnd.uniform(-30, 30), 596 + rnd.uniform(-14, 18), 6, None, (0xff8ab0, 0xffe07a, 0xffffff)[k % 3]) for k in range(5)]
        [a.line([(rnd.uniform(0, 1300), y), (rnd.uniform(0, 1300), y + rnd.uniform(-4, 4))], mixc(rgb(0x3a3f80), (255, 255, 255), .08), 2) for y in range(20, 380, 24)]
    board('th_back', 1300, 650, 0, back)
    def dome(a):
        a.grad(0, 0, 800, 800, 0x8fc4e8, 0xf6e6c8); rnd = random.Random(4)
        for _ in range(46): x, y = rnd.uniform(40, 760), rnd.uniform(40, 760); [a.oval(x + 26 * k, y + rnd.uniform(-10, 10), 34, 20, 0xfffaf0) for k in range(4)]
        for q in range(6): t = math.radians(60 * q); x, y = 400 + 235 * math.cos(t), 400 + 235 * math.sin(t); (a.oval(x, y, 40, None, 0xf0c39c), a.poly([(x - 40, y + 30), (x - 110, y - 20), (x - 50, y + 60)], W), a.poly([(x + 40, y + 30), (x + 110, y - 20), (x + 50, y + 60)], W), a.rect(x - 34, y + 34, x + 34, y + 84, (0xd98a9a, 0x8aa8d9)[q % 2], 10), a.oval(x - 12, y - 4, 5, None, K), a.oval(x + 12, y - 4, 5, None, K), a.arc(x, y + 8, 14, 10, 10, 170, K, 4), a.rect(x - 30, y - 52, x + 30, y - 36, 0xc94a3a, 4))
        a.arc(400, 400, 384, 384, 0, 360, G, 18); a.arc(400, 400, 120, 120, 0, 360, G, 10)
    board('th_dome', 800, 800, 0xe9d9b8, dome)
    def bill(t1, t2, sub, foot, c, pic):
        def f(a): a.rect(0, 0, 600, 850, c); a.rect(22, 22, 578, 828, None, 12, G, 5); a.text('THE GRAND THEATRE PRESENTS', 300, 66, 26, C); pic(a); a.text(t1, 300, 560, 92, G, 520); a.text(t2, 300, 656, 92, C, 520); a.text(sub, 300, 734, 32, C, 520); a.text(foot, 300, 786, 28, G, 520)
        return f
    board('th_bill1', 600, 850, 0, bill('HAMLET', 'AND CHEESE', 'A TRAGEDY IN THREE SLICES', 'BRING A NAPKIN', 0x3a1230, lambda a: (a.oval(300, 300, 130, 140, 0xf3ead4), a.rect(240, 400, 360, 470, 0xf3ead4, 14), a.oval(250, 300, 34, 40, K), a.oval(350, 300, 34, 40, K), a.poly([(300, 340), (282, 376), (318, 376)], K), [a.line([(262 + 25 * i, 425), (262 + 25 * i, 466)], K, 5) for i in range(4)], a.poly([(130, 176), (470, 176), (520, 226), (80, 226)], 0xffc83a), a.rect(100, 150, 500, 182, 0xe0a860, 14), [a.oval(170 + 110 * i, 200, 12, 9, 0xe0a020) for i in range(4)])))
    board('th_bill2', 600, 850, 0, bill('ROMEO', '& BROTEIN', 'WHEREFORE ART THOU, LEG DAY?', 'ONE NIGHT ONLY (IT FELT LIKE TWO)', 0x1a2a4a, lambda a: bust(a, 300, 290, 130, 0xd42a2a, **{k: v for k, v in BRUTUS.items() if k != 'shirt'})))
    def rules(a): a.rect(0, 0, 520, 700, C); a.rect(16, 16, 504, 684, None, 10, R_, 5); a.text('BACKSTAGE', 260, 72, 64, R_); [a.text(t, 260, 164 + 66 * i, 36, K, 460) for i, t in enumerate(('NO WHISTLING', 'NO REAL SWORDS', 'NO REAL TEARS (OVERTIME)', 'DO NOT FEED THE TENOR', 'TRAPDOOR IS NOT A TOILET', 'BIX IS NOT IN THE CAST'))]; a.text('- THE DIRECTOR', 260, 620, 36, R_)
    board('th_rules', 520, 700, 0, rules)
    def star(a): a.star(200, 200, 190, G); a.text('STAR', 200, 190, 62, R_); a.text('(ALLEGEDLY)', 200, 236, 26, R_)
    board('th_star', 400, 400, 0x5a2a1a, star)
    def script(a): a.rect(0, 0, 300, 420, 0xfffdf4); a.text('ACT ONE', 150, 50, 40, K); [a.rect(40, 90 + 22 * i, 40 + 220 * (.6 + .4 * math.sin(i * 7)), 98 + 22 * i, 0x9a9a92) for i in range(13)]; a.text('LOUDER!!', 170, 230, 56, 0xd42a2a); a.arc(150, 330, 110, 30, 0, 360, 0xd42a2a, 5)
    board('th_script', 300, 420, 0, script)
    def coats(a): a.rect(0, 0, 700, 160, R_); a.rect(8, 8, 692, 152, None, 10, G, 4); a.text('COATS $4 - CAPES $9', 350, 60, 58, G, 640); a.text('NO GYM BAGS. NO GYM SMELLS.', 350, 118, 32, C)
    board('th_coats', 700, 160, 0, coats)
    def bar(a): a.rect(0, 0, 700, 160, R_); a.rect(8, 8, 692, 152, None, 10, G, 4); a.text('INTERVAL BAR', 350, 60, 66, G, 640); a.text('FIZZY JUICE $14 - TAP WATER, SIGNED $9', 350, 118, 30, C, 640)
    board('th_bar', 700, 160, 0, bar)


def bear(a, x, y, s, c=0xb5793f):
    lt = 0xe8c79a; [(a.oval(x + q * s * .62, y - s * .68, s * .3, None, c), a.oval(x + q * s * .62, y - s * .68, s * .16, None, lt)) for q in (-1, 1)]; a.oval(x, y, s, s * .92, c); a.oval(x, y + s * .3, s * .44, s * .34, lt); [a.oval(x + q * s * .36, y - s * .14, s * .1, None, K) for q in (-1, 1)]; a.oval(x, y + s * .16, s * .14, s * .1, K); a.arc(x, y + s * .3, s * .16, s * .14, 10, 170, K, max(3, s * .05))


def sock(a, x, y, s, c, c2):
    a.rect(x - s * .3, y - s, x + s * .3, y + s * .5, c, s * .08); a.rect(x - s * .3, y + s * .2, x + s * .85, y + s * .75, c, s * .26); a.rect(x - s * .34, y - s * 1.05, x + s * .34, y - s * .8, c2, s * .05); [a.rect(x - s * .3, y - s * (.55 - .32 * i), x + s * .3, y - s * (.43 - .32 * i), c2) for i in range(2)]; a.oval(x + s * .72, y + s * .48, s * .16, s * .24, c2)


def mall():
    CO, WH, GR, NV = 0xc77a4a, 0xf7f3ea, 0x3f8f5a, 0x14304f; SH = (('KICKS & CO', 0xe63946), ('PLUGGED IN', 0x1a5fb4), ('GLOW UP', 0xe86aa0), ('FLUFF FACTORY', 0xb5793f), ('SOCKS ONLY', 0xff7f51), ('THREADS', 0x18a7a0), ('PAGE ONE', 0x6a4c93), ('BLING-ISH', 0xc9a227))
    def map_(a):
        a.rect(0, 0, 700, 1000, WH); a.rect(0, 0, 700, 130, NV); a.text('BRICKVILLE MALL', 350, 66, 66, W, 640); a.rect(250, 190, 450, 800, 0xe4efe6)
        for i, (n, c) in enumerate(SH): x0 = 60 if i < 4 else 460; y = 650 - 150 * (i % 4); a.rect(x0, y, x0 + 180, y + 140, c, 10); a.text(n, x0 + 90, y + 70, 30, W, 164)
        a.rect(60, 176, 640, 188, CO); a.rect(250, 200, 450, 330, 0xf0b23a, 10); a.text('FOOD', 350, 250, 42, NV); a.text('(FINALLY)', 350, 294, 26, NV); [a.rect(302 + 52 * q, 440, 346 + 52 * q, 610, 0x8a94a0, 6) for q in (0, 1)]; a.oval(350, 720, 34, None, 0x4fb0e0); a.poly([(330, 850), (370, 850), (350, 815)], 0xd42a2a); a.oval(350, 868, 24, None, 0xd42a2a); a.text('YOU ARE HERE', 350, 912, 42, 0xd42a2a); a.text('(WE ARE ALL SOMEWHERE)', 350, 958, 28, NV)
    board('mal_map', 700, 1000, 0, map_)
    def menu(t, rows, c, c2, pic):
        def f(a): a.rect(0, 0, 900, 420, c); a.rect(12, 12, 888, 408, None, 14, c2, 5); a.text(t, 450, 62, 66, c2, 640); pic(a); prices(a, 60, 146, 780, rows, 42, W, c2, 62)
        return f
    def burg(a, x): a.rect(x - 46, 34, x + 46, 62, 0xe8a24a, 14); a.rect(x - 48, 62, x + 48, 70, 0x5fae3a); a.rect(x - 46, 70, x + 46, 82, 0x6a3a1e, 5); a.rect(x - 46, 82, x + 46, 96, 0xe8a24a, 6)
    board('mal_f1', 900, 420, 0, menu('BURGER BARN', (('BURGER', '$8'), ('BIGGER BURGER', '$11'), ('WHY BURGER', '$19'), ('FRIES (CURLY)', '$5')), 0x8a1c1c, 0xffd23f, lambda a: [burg(a, x) for x in (100, 800)]))
    board('mal_f2', 900, 420, 0, menu('WOK THIS WAY', (('NOODLES (LONG)', '$9'), ('NOODLES (LONGER)', '$10'), ('RICE, ALL OF IT', '$12'), ('FORTUNE COOKIE', 'IT SAYS NO')), 0x12403a, 0xffa94d, lambda a: [(a.poly([(x - 44, 56), (x + 44, 56), (x + 26, 98), (x - 26, 98)], 0xf4ead8), [a.arc(x - 24 + 16 * i, 52, 14, 14, 180, 360, 0xffd98a, 6) for i in range(4)], a.line([(x, 60), (x + 40, 14)], 0xc94a3a, 5)) for x in (100, 800)]))
    board('mal_f3', 900, 420, 0, menu('SALAD? REALLY?', (('LEAF', '$9'), ('TWO LEAVES', '$17'), ('SALAD WITH A BURGER IN IT', '$14'), ('KALE (WARNING)', '$8')), 0x24602e, 0xe8f7b0, lambda a: [(a.oval(x, 62, 46, 30, 0x7fd05a), a.oval(x - 16, 54, 14, None, 0xd42a2a), a.rect(x - 48, 66, x + 48, 98, W, 14)) for x in (90, 810)]))
    def ban(t1, t2, c, pic):
        def f(a): a.rect(0, 0, 500, 760, c); a.halft(0, 480, 500, 760, mixc(rgb(c), (0, 0, 0), .14), 22, 6); pic(a); a.text(t1, 250, 560, 92, W, 440); a.text(t2, 250, 654, 50, 0xffe46a, 440)
        return f
    board('mal_b1', 500, 760, 0, ban('SALE', 'UP TO 0% OFF', 0xc77a4a, lambda a: (a.star(250, 260, 190, 0xffe46a, 12, .72), a.text('0%', 250, 262, 150, 0xc0392b))))
    board('mal_b2', 500, 760, 0, ban('SOCKS', 'BUY 1, LOSE 1', 0x3f8f5a, lambda a: (sock(a, 170, 260, 140, 0xff7f51, W), sock(a, 330, 240, 120, 0x6a4c93, 0xffe46a))))
    board('mal_b3', 500, 760, 0, ban('HUG ME', 'NOT YOU, BIX', 0x2b6f95, lambda a: bear(a, 250, 270, 150)))
    def tv(k):
        def f(a):
            if k == 0: a.grad(0, 0, 640, 360, 0x35a0e0, 0xbfe8ff); a.oval(520, 80, 44, None, 0xffe46a); a.poly([(0, 360), (0, 250), (170, 150), (330, 270), (460, 190), (640, 290), (640, 360)], 0x3f9a4a); a.text('16K. YOU HAVE 2 EYES.', 320, 326, 40, W, 600, out=K, ow=4)
            if k == 1: a.rect(0, 0, 640, 360, 0x14121f); a.rays(320, 180, 420, 0x2a1f4a, 16); bust(a, 320, 180, 74, 0xd42a2a, **{q: v for q, v in BRUTUS.items() if q != 'shirt'}); a.text('LIVE: YOU', 100, 40, 36, 0xff4a4a)
            if k == 2: a.rect(0, 0, 640, 360, 0x0c2a1c); [a.rect(60 + 90 * i, 300 - 40 * ((i * 3) % 6 + 1), 120 + 90 * i, 300, (0x4fd07a, 0xffd23f)[i % 2]) for i in range(6)]; a.text('BATTERY: 3%', 320, 60, 60, W)
            if k == 3: a.rect(0, 0, 640, 360, 0x101a3a); bear(a, 320, 170, 110); a.text('FLUFF-TV', 320, 322, 46, 0xffe46a)
        return f
    for k in range(4): board(f'mal_tv{k}', 640, 360, 0, tv(k))
    def pret(a): a.rect(0, 0, 800, 200, 0x5a2a1a); [(a.arc(x - 26, 92, 30, 34, 60, 400, 0xd98a3a, 15), a.arc(x + 26, 92, 30, 34, 140, 480, 0xd98a3a, 15), [a.oval(x + q, 70 + abs(q) * .5, 4, None, W) for q in (-40, -20, 0, 20, 40)]) for x in (92, 708)]; a.text('KNOT NOW, BIX', 400, 74, 70, 0xffd98a, 470); a.text('PRETZELS $6 - SALT: YES', 400, 146, 36, W, 470)
    board('mal_pret', 800, 200, 0, pret)
    def ride(a): a.rect(0, 0, 400, 160, 0xffd23f); a.text('MAX 60 LBS', 200, 50, 54, NV, 360); a.text('(WE MEAN YOU, BRUTUS)', 200, 112, 32, 0xc0392b, 360)
    board('mal_ride', 400, 160, 0, ride)
    def hours(a): a.rect(0, 0, 500, 640, NV); a.rect(14, 14, 486, 626, None, 12, CO, 5); a.text('MALL HOURS', 250, 74, 62, CO, 430); [a.text(t, 250, 176 + 74 * i, 40, W, 430) for i, t in enumerate(('MON-SAT: YES', 'SUNDAY: SOFTLY', 'NO RUNNING', 'NO LIFTING THE', 'KIOSKS (BRUTUS)', 'LOST KIDS: AISLE 3'))]
    board('mal_hours', 500, 640, 0, hours)
    def shoe(a): a.rect(0, 0, 900, 300, 0xe63946); a.text('RUN FROM YOUR PROBLEMS', 450, 110, 78, W, 820); a.text('NOW IN SIZE 47-WIDE', 450, 208, 50, 0xffe46a, 820)
    board('mal_shoe', 900, 300, 0, shoe)
    def glow(a): a.grad(0, 0, 500, 700, 0xffd6e6, 0xf08ab8); head(a, 250, 300, 130, 0xf0c39c, hair=0x5a2a4a) if False else (a.oval(250, 300, 150, 176, 0xf0c39c), a.oval(196, 280, 26, None, W), a.oval(304, 280, 26, None, W), a.oval(196, 282, 12, None, K), a.oval(304, 282, 12, None, K), a.oval(250, 390, 40, 18, 0xd42a5a), [a.oval(250 + 118 * math.cos(q), 330 + 90 * math.sin(q), 40, 32, 0x9ad0a0) for q in (.2, 2.9)]); a.poly([(98, 250), (120, 130), (250, 70), (380, 130), (402, 250), (330, 190), (250, 172), (170, 190)], W), a.oval(250, 92, 74, 54, W), a.text('GLOW UP', 250, 570, 96, W, 440, out=0xb0326a, ow=5); a.text('OR AT LEAST STAY HOME', 250, 650, 34, 0x8a1c4a, 440)
    board('mal_glow', 500, 700, 0, glow)


def funland():
    MG, CY, YL, NV = 0xe6297a, 0x12a5c8, 0xffc21a, 0x2a1a4a
    def ch(a): a.rect(0, 0, 900, 260, MG); a.halft(0, 0, 900, 260, 0xf04a92, 24, 6); a.text('CHURROS', 450, 104, 150, YL, 600, out=NV, ow=8); a.text('LONGER THAN BIX\'S ATTENTION', 450, 212, 46, W, 640); [(a.poly([(x - 16, 40), (x + 16, 40), (x + 26, 230), (x - 6, 230)], 0xc9853a), [a.line([(x - 14 + i * 1.2, 56 + 24 * i), (x + 20 + i * .6, 48 + 24 * i)], 0xf0c078, 4) for i in range(8)]) for x in (70, 122, 778, 830)]
    board('fair_churros', 900, 260, 0, ch)
    def tk(a): a.rect(0, 0, 900, 240, NV); a.rect(12, 12, 888, 228, None, 16, YL, 6); a.text('TICKETS', 450, 92, 130, YL, 780); a.text('REFUNDS: ALSO TICKETS', 450, 188, 46, 0x7fe6ff, 780)
    board('fair_tickets', 900, 240, 0, tk)
    def hs(a):
        a.rect(0, 0, 400, 900, CY); a.rect(0, 0, 400, 150, NV); a.text('YOU MUST BE', 200, 48, 50, W, 370); a.text('THIS TALL', 200, 106, 62, YL, 370); a.rect(0, 190, 400, 210, W); a.poly([(400, 160), (330, 200), (400, 240)], YL)
        bust(a, 190, 700, 92, 0xff7a2f) if False else None
        for y, t in ((330, 'BRUTUS: FINE'), (610, 'BIX: NICE HAIR'), (760, 'BIX, NO HAIR')): a.line([(40, y), (360, y)], W, 5); a.text(t, 200, y - 26, 38, W, 320)
        a.text('NO TIPTOES. WE KNOW.', 200, 850, 34, NV, 370)
    board('fair_height', 400, 900, 0, hs)
    def mp(a):
        a.rect(0, 0, 700, 900, 0xfff1d0); a.rect(0, 0, 700, 130, MG); a.text('FUNLAND MAP', 350, 66, 76, W, 640); a.line([(350, 860), (350, 200)], 0xe0b08a, 70)
        for x, y, r, c, t in ((520, 700, 78, MG, 'CAROUSEL'), (540, 470, 104, CY, 'THE BIG WHEEL'), (520, 250, 72, YL, 'SWINGS')): a.oval(x, y, r, None, c); a.text(t, x, y, 34, W if c != YL else NV, r * 1.8)
        for y, t, c in ((760, 'RINGS (RIGGED)', 0xe6297a), (650, 'DUCKS (ANGRY)', 0x12a5c8), (540, 'POPCORN', 0xffb81c), (430, 'HIT IT!', 0x7a4fc0), (320, 'CHURROS', 0xff7a2f)): a.rect(40, y - 40, 270, y + 40, c, 12); a.text(t, 155, y, 34, W, 214)
        a.poly([(330, 830), (370, 830), (350, 868)], 0xd42a2a); a.text('YOU (LOST)', 350, 880, 30, 0xd42a2a, 300)
    board('fair_map', 700, 900, 0, mp)


ALL = dict(bakery=bakery, cinema=cinema, theatre=theatre, mall=mall, funland=funland)


def main(): [ALL[n]() for n in (sys.argv[1:] or ALL)]


if __name__ == '__main__': main()
