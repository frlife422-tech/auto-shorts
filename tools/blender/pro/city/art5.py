"""Printed matter and screens of the fifth wave: stadium (arcade below). python3 -m city.art5 [stadium ...]"""
import math, random, sys
from .art import *
from .art import A, rgb, mixc, board, bust, head, prices, slice_, barbell, BIX, BRUTUS, TONY, VO, SIND, SS
from .art4 import popc, glorp, cup
W, K = 0xffffff, 0x15161a
RD, NV, CR, GD, GR = 0xc8322a, 0x18284f, 0xfff1d6, 0xffc72e, 0x2f8f46
ADS = (("TONY'S PIZZA: 8 SLICES. SHARE 0.", 0xc8322a, W), ('SWEET CRUMBS - DO NOT LICK THE GLASS', 0xa9d5ee, NV), ('GLORP COLA - THREE EYES, NO SUGAR', 0x6a2fa0, 0xb8ff5a), ('BIX RENTALS: IT WORKED YESTERDAY', 0xffc72e, K), ('KNOT NOW PRETZELS', 0x5a2a1a, 0xffd98a), ('GYM: SKIP THE ADS, NOT LEG DAY', K, 0xff7a2f), ('THIS SPACE COST $4', W, NV), ('GRANDMA KNITS NETS', 0xf08fb0, W))


def ball(a, x, y, r):
    a.oval(x, y, r, None, W, K, max(2, r * .06)); a.poly([(x + r * .36 * math.cos(math.radians(90 + 72 * i)), y - r * .36 * math.sin(math.radians(90 + 72 * i))) for i in range(5)], K)
    for i in range(5): q = math.radians(90 + 72 * i); a.line([(x + r * .36 * math.cos(q), y - r * .36 * math.sin(q)), (x + r * .72 * math.cos(q), y - r * .72 * math.sin(q))], K, r * .06); a.poly([(x + r * .7 * math.cos(q + e), y - r * .7 * math.sin(q + e)) for e in (-.24, .24)] + [(x + r * .93 * math.cos(q + e), y - r * .93 * math.sin(q + e)) for e in (.3, -.3)], K)


def stadium():
    def ad(t, c, f):
        def g(a): a.rect(0, 0, 1200, 150, c); [a.poly([(x, 150), (x + 40, 150), (x + 90, 0), (x + 50, 0)], mixc(rgb(c), (0, 0, 0), .16)) for x in (0, 60, 1050, 1110)]; a.text(t, 600, 78, 84, f, 900)
        return g
    for i, q in enumerate(ADS): board(f'std_ad{i}', 1200, 150, 0, ad(*q))
    def score(k):
        def g(a):
            a.grad(0, 0, 1280, 640, 0x0a1026, 0x1a2a5c); a.rect(0, 0, 1280, 92, RD); a.text('BRICKVILLE ARENA', 640, 48, 62, W, 900)
            if k in (0, 4):
                a.text('BRICKS', 280, 170, 84, 0xff8a7a, 420); a.text('VISITORS', 1000, 170, 84, 0x9ad0ff, 420); a.text('1' if k else '0', 280, 340, 260, GD if k else W); a.text('0', 1000, 340, 260, W); a.text('89:59', 640, 330, 120, GD); a.text('(SINCE TUESDAY)', 640, 430, 40, W); ball(a, 640, 206, 48); a.rect(0, 520, 1280, 640, K); a.text('GOAL! NOBODY KICKED IT.' if k else 'NEXT GOAL WINS A PIZZA. BRUTUS IS NOW PLAYING.', 640, 580, 54, GD, 1200)
            if k == 1: a.rays(640, 366, 900, 0x24387a, 18); a.rect(0, 0, 1280, 92, RD); a.text('BRICKVILLE ARENA', 640, 48, 62, W, 900); a.text('GOAL!', 640, 330, 330, GD, 1100, out=RD, ow=14); a.text('(ASK YOUR NEIGHBOR HOW)', 640, 560, 62, W, 1100)
            if k == 2: a.text('VIDEO REVIEW', 640, 180, 110, W, 1100); [a.rect(150 + 200 * i, 290, 320 + 200 * i, 450, (0x2a3f86, 0x32509f)[i % 2], 14) for i in range(5)]; [bust(a, 235 + 200 * i, 372, 34, c, **{q: v for q, v in p.items() if q != 'shirt'}) for i, (p, c) in enumerate(((BIX, RD), (BRUTUS, GD), (TONY, W), (VO, 0xf08fb0), (SIND, 0x9ad0ff)))]; a.text('NOBODY SAW ANYTHING', 640, 560, 72, GD, 1100)
            if k == 3: a.rect(330, 130, 950, 600, 0xf08fb0, 30); bust(a, 640, 330, 120, W, **{q: v for q, v in VO.items() if q != 'shirt'}); a.text('KISS CAM', 640, 550, 90, W, 560); [a.text('<3', x, 350, 130, RD) for x in (170, 1110)]
        return g
    for k in range(5): board(f'std_score{k}', 1280, 640, 0, score(k))
    def tactics(a):
        a.rect(0, 0, 1000, 640, 0x2f7f45); [a.rect(0, 80 * i, 1000, 80 * i + 40, 0x348a4c) for i in range(8)]; a.rect(24, 24, 976, 616, None, 0, W, 6); a.line([(500, 24), (500, 616)], W, 6); a.oval(500, 320, 84, None, None, W, 6); [a.rect(*q, None, 0, W, 6) for q in ((24, 180, 150, 460), (850, 180, 976, 460))]
        for x, y, t in ((96, 320, 'GK'), (250, 130, '2'), (250, 510, '3'), (420, 320, '7'), (390, 170, '10'), (390, 470, '10')): a.oval(x, y, 32, None, RD, W, 4); a.text(t, x, y, 32, W)
        for x, y in ((640, 180), (690, 330), (640, 470), (780, 250), (900, 320)): a.line([(x - 24, y - 24), (x + 24, y + 24)], 0xfff27a, 9); a.line([(x - 24, y + 24), (x + 24, y - 24)], 0xfff27a, 9)
        P = [(452, 320), (520, 390), (600, 400), (560, 520), (700, 560), (800, 520)]; a.line(P, W, 8); a.poly([(842, 494), (800, 496), (816, 542)], W); slice_(a, 900, 520, 52); a.text('1. PASS TO BRUTUS   2. RUN AWAY', 500, 66, 46, W, 900)
    board('std_tactics', 1000, 640, 0, tactics)
    def backdrop(a):
        a.rect(0, 0, 1200, 700, W); T = (("TONY'S", 0xc8322a), ('GLORP COLA', 0x6a2fa0), ('BRICKS FC', NV), ('CRUMBS', 0x2f6f95), ('BIX RENTALS', 0xd08a00))
        for r in range(5):
            for c in range(5): t, q = T[(c + 2 * r) % 5]; x, y = 120 + 240 * c, 70 + 140 * r; a.rect(x - 106, y - 44, x + 106, y + 44, q if (r + c) % 2 else W, 12, q, 5); a.text(t, x, y, 44, W if (r + c) % 2 else q, 184)
    board('std_press', 1200, 700, 0, backdrop)
    def menu(a):
        a.rect(0, 0, 1000, 460, NV); a.text('HALFTIME SNACKS', 500, 56, 76, GD, 900)
        prices(a, 60, 136, 880, (('HOT DOG (WARM DOG)', '$5'), ('NACHOS, CHEESE OPTIONAL', '$6'), ('POPCORN AS TALL AS BIX', '$9'), ('GLORP COLA 2 L', '$4'), ('SOUP IN A HAT', '$8')), 50, W, GD, 64)
    board('std_menu', 1000, 460, 0, menu)
    def snack(a): a.rect(0, 0, 1200, 220, RD); [a.rect(100 * i, 180, 100 * i + 50, 220, W) for i in range(12)]; a.text('EXTRA TIME SNACKS', 600, 92, 120, GD, 900); popc(a, 84, 96, 52); popc(a, 1116, 96, 52)
    board('std_snack', 1200, 220, 0, snack)
    def rules(a): a.rect(0, 0, 500, 700, CR); a.rect(14, 14, 486, 686, None, 10, RD, 6); a.text('TEAM RULES', 250, 74, 70, RD, 430); [a.text(t, 250, 160 + 66 * i, 38, NV, 430) for i, t in enumerate(('1. SOCKS: TWO', '2. BALL: ROUND', '3. NO DIVING (NEY)', '4. NO POSING (CRIS)', '5. WAKE UP LEO', '6. BRUTUS: GENTLY', '7. BIX IS NOT', 'THE COACH'))]
    board('std_rules', 500, 700, 0, rules)
    def tick(a): a.rect(0, 0, 700, 420, NV); a.text('TICKETS', 350, 62, 88, GD); prices(a, 50, 150, 600, (('SEAT', '$10'), ('SEAT WITH A VIEW', '$40'), ('STANDING ON A SEAT', '$0*'), ('* PLUS HOSPITAL', '$$$')), 44, W, GD, 66)
    board('std_tick', 700, 420, 0, tick)
    def match(t1, t2, c, pic):
        def f(a): a.rect(0, 0, 600, 850, c); a.rays(300, 400, 700, mixc(rgb(c), (255, 255, 255), .12), 18); pic(a); a.text(t1, 300, 96, 110, W, 540, out=K, ow=5); a.text(t2, 300, 760, 62, GD, 540, out=K, ow=4)
        return f
    board('std_p1', 600, 850, 0, match('MATCH DAY', 'BRING YOUR OWN BALL', RD, lambda a: ball(a, 300, 430, 190)))
    board('std_p2', 600, 850, 0, match('FEEL THE NOISE', '(EARPLUGS $3)', NV, lambda a: bust(a, 300, 400, 130, GD, **{q: v for q, v in BRUTUS.items() if q != 'shirt'})))
    board('std_p3', 600, 850, 0, match('GRANDMA CUP', '1ST PRIZE: COOKIES', 0x8a4fa8, lambda a: bust(a, 300, 400, 130, 0xf08fb0, **{q: v for q, v in VO.items() if q != 'shirt'})))
    def ban(t, c, f): return lambda a: (a.rect(0, 0, 1000, 220, c), a.text(t, 500, 112, 110, f, 920))
    for i, (t, c, f) in enumerate((('BRUTUS, CATCH ME!', W, RD), ('BIX OWES ME $5', GD, K), ('MY GRANDMA IS FASTER', 0xf08fb0, W), ('WRONG STADIUM, SORRY', NV, W))): board(f'std_ban{i}', 1000, 220, 0, ban(t, c, f))
    def lite(a): a.rect(0, 0, 300, 500, K, 40); a.text('8:88', 150, 100, 100, 0xff5a3a, 260); a.text('+3 DAYS', 150, 220, 70, GD, 270); a.text('SWAP: 7', 150, 330, 66, 0x5aff8a, 270); a.text('FOR SOUP', 150, 410, 56, W, 270)
    board('std_board4', 300, 500, 0, lite)


ALL = dict(stadium=stadium)


def main(): [ALL[n]() for n in (sys.argv[1:] or ALL)]


if __name__ == '__main__': main()
