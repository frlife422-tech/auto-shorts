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


ALL = dict(bakery=bakery, cinema=cinema)


def main(): [ALL[n]() for n in (sys.argv[1:] or ALL)]


if __name__ == '__main__': main()
