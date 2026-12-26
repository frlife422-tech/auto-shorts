"""Printed matter and screens of the second wave: bank, police station, laundry, barber shop. python3 -m city.art2"""
import math, random
from PIL import ImageDraw
from .art import *
from .art import A, rgb, mixc, board, bust, head, prices, slice_, BIX, BRUTUS, TONY, VO, SIND, SS
W, K = 0xffffff, 0x15161a
COP = dict(skin=0xb98058, hair=0x3a2015, hat='cop', mood='flat'); BARB = dict(skin=0x7a4a2f, hair=0x17110e); PRENDA = dict(skin=0xeebb94, hair=0xb5562a, glasses=True)


def pig(a, x, y, s, c=0xff8fb0, d=0xd9648a, slot=True):
    """Piggy bank in profile, snout to the left."""
    [a.rect(x + k * s, y + s * .5, x + (k + .22) * s, y + s * .95, d, s * .06) for k in (-.62, -.3, .22, .5)]; a.oval(x, y, s, s * .72, c); a.poly([(x - s * .62, y - s * .5), (x - s * .42, y - s * .95), (x - s * .2, y - s * .6)], d); a.rect(x - s * 1.12, y - s * .16, x - s * .82, y + s * .24, d, s * .08); [a.oval(x - s * 1.03 + k * s * .1, y + s * .04, s * .03, s * .06, 0x7a2a48) for k in (0, 1)]; a.oval(x - s * .6, y - s * .14, s * .1, None, W); a.oval(x - s * .62, y - s * .14, s * .055, None, K); a.arc(x + s * 1.06, y - s * .1, s * .14, s * .14, 0, 320, d, s * .06); slot and a.rect(x - s * .1, y - s * .68, x + s * .3, y - s * .6, 0x7a2a48, s * .03)


def coin(a, x, y, r): a.oval(x, y, r, None, 0xc98a14); a.oval(x, y, r * .86, None, 0xffc93a); a.text('$', x, y, r * 1.3, 0xb87a10)


def bank():
    G, GD, CR = 0x0f3d2e, 0xd9b45a, 0xf6efdc
    def founder(a):                                                               # oil portrait
        a.grad(0, 0, 700, 900, 0x4a3420, 0x1c1410); a.oval(350, 380, 330, 380, 0x5c4328); a.rect(120, 620, 580, 900, 0x1f2430, 60); a.poly([(290, 620), (410, 620), (350, 760)], W); a.poly([(300, 640), (350, 668), (300, 700)], 0x8c1c2e); a.poly([(400, 640), (350, 668), (400, 700)], 0x8c1c2e); head(a, 350, 440, 145, skin=0xeec0a0, hair=0xd8d2c8, mus=True, mood='flat', brow=-.08); a.rect(180, 270, 520, 300, 0x14161c, 8); a.rect(225, 90, 475, 280, 0x14161c, 10); a.rect(225, 236, 475, 268, 0x8c1c2e); a.oval(432, 432, 50, None, None, GD, 9); a.line([(478, 450), (500, 620)], GD, 4); a.arc(350, 760, 90, 40, 20, 160, GD, 6)
    board('bank_founder', 700, 900, 0, founder)
    def rates(a):
        a.rect(0, 0, 900, 620, G); a.rect(14, 14, 886, 606, None, 0, GD, 5); a.text("TODAY'S RATES", 450, 74, 74, GD, 800); a.rect(60, 124, 840, 128, GD); prices(a, 70, 186, 760, (('SAVINGS', '0.0001%'), ('LOANS', '19%'), ('LOANS TO BIX', '400%'), ('CLOSING YOUR ACCOUNT', '$25'), ('ASKING WHY', '$5')), 50, CR, 0xffd977, 76); a.text('RATES MAY CHANGE WHILE YOU READ THIS', 450, 568, 26, GD, 800)
    board('bank_rates', 900, 620, 0, rates)
    def save(a): a.grad(0, 0, 600, 850, 0x1f8a63, 0x0b3a2a); a.rays(300, 430, 720, 0x25996f, 16); a.text('SAVE TODAY', 300, 88, 96, W, 540); a.text('SNACK TOMORROW', 300, 172, 60, 0xffd977, 540); pig(a, 320, 450, 170); [coin(a, x, y, 32) for x, y in ((330, 270), (260, 226), (400, 218), (180, 700), (250, 716), (320, 700), (392, 714), (460, 702))]; a.text('BRICKVILLE BANK', 300, 800, 42, CR, 520)
    def smile(a): a.rect(0, 0, 600, 850, CR); a.rect(0, 0, 600, 250, G); a.text('WE TRUST', 300, 84, 100, CR, 520); a.text('EVERYONE', 300, 184, 100, GD, 520); a.rect(150, 390, 400, 520, 0x2a2f38, 18); a.rect(396, 420, 470, 490, 0x14161c, 10); a.oval(470, 455, 40, None, 0x3a4654); a.oval(470, 455, 22, None, 0x9fd8ff); a.oval(196, 430, 11, None, 0xff3b30); a.rect(235, 520, 285, 610, 0x2a2f38); a.rect(190, 606, 330, 630, 0x2a2f38, 6); a.text('SMILE FOR CAMERAS', 300, 712, 48, G, 520); a.text('1 THROUGH 46', 300, 772, 48, G, 520)
    def loan(a): a.rect(0, 0, 600, 850, 0x173a63); a.rect(24, 24, 576, 826, None, 10, GD, 5); a.text('NEED A LOAN?', 300, 100, 78, W, 500); bust(a, 300, 330, 92, 0xd98a2a, **BIX); a.rect(24, 560, 576, 826, 0x0f2946); a.text('SO DOES HE.', 300, 626, 66, 0xffd977, 500); a.text('GET IN LINE.', 300, 706, 66, W, 500); a.text('(HE HAS BEEN HERE SINCE TUESDAY)', 300, 776, 24, 0x9fb8e8, 500)
    for n, f in (('bank_save', save), ('bank_smile', smile), ('bank_loan', loan)): board(n, 600, 850, 0, f)
    def atm(a): a.grad(0, 0, 480, 360, 0x0f4a78, 0x0a2440); a.rect(0, 0, 480, 56, G); a.text('BRICKVILLE BANK', 240, 29, 32, GD); a.text('BALANCE', 40, 100, 30, 0x9fd8ff, al='l'); a.text('$0.47', 440, 100, 44, W, al='r'); a.text('FEE TO SEE THIS', 40, 160, 30, 0x9fd8ff, al='l'); a.text('$3.00', 440, 160, 44, 0xffb0a0, al='r'); a.rect(40, 206, 440, 262, 0xb3201f, 10); a.text('NICE TRY, BIX', 240, 235, 36, W); a.text('TAKE YOUR CARD. PLEASE. TAKE IT.', 240, 316, 22, 0x9fd8ff, 440)
    board('scr_atm', 480, 360, 0, atm)
    def teller(a): a.rect(0, 0, 640, 400, 0xeef3ee); a.rect(0, 0, 640, 46, G); a.text('ACCOUNTS', 20, 24, 28, GD, al='l'); a.text('TELLER 2', 620, 24, 22, CR, al='r'); [(a.rect(16, 62 + i * 54, 624, 108 + i * 54, 0xdbe8df if i % 2 else W, 6), a.text(n_, 34, 86 + i * 54, 25, 0x22352c, al='l'), a.text(v, 606, 86 + i * 54, 25, c, al='r')) for i, (n_, v, c) in enumerate((('TONY', '$8,214.00', 0x1b7a45), ('GRANNY', '$912,006.10', 0x1b7a45), ('BRUTUS', '$61.00', 0x1b7a45), ('BIX', '-$340.53', 0xc22a22), ('THE PIGEON', '$2,000.00', 0x1b7a45), ('THE MAYOR', 'PRIVATE', 0x555555)))]
    board('scr_teller', 640, 400, 0, teller)
    def cctv(a):
        a.rect(0, 0, 640, 360, 0x05070a); rnd = random.Random(4)
        for i, (t, f) in enumerate((('CAM 1 LOBBY', 0), ('CAM 2 VAULT', 1), ('CAM 3 STREET', 2), ('CAM 4 PIG', 3))):
            x, y = 6 + 317 * (i % 2), 6 + 176 * (i // 2); a.rect(x, y, x + 311, y + 170, 0x23302c); a.poly([(x, y + 170), (x + 311, y + 170), (x + 230, y + 86), (x + 80, y + 86)], 0x3b4b45); a.rect(x + 80, y + 20, x + 230, y + 86, 0x2f3d38)
            if f == 0: [a.rect(x + 40 + 44 * k, y + 80, x + 58 + 44 * k, y + 130, 0x9fb5aa, 4) for k in range(5)]; [a.rect(x + 42 + 44 * k, y + 62, x + 56 + 44 * k, y + 78, 0xc8d8d0, 3) for k in range(5)]
            elif f == 1: a.oval(x + 155, y + 84, 58, None, 0x90a69b); a.oval(x + 155, y + 84, 40, None, 0x5a6d64); [a.line([(x + 155 - 34 * math.cos(q), y + 84 - 34 * math.sin(q)), (x + 155 + 34 * math.cos(q), y + 84 + 34 * math.sin(q))], 0xc8d8d0, 5) for q in (0, 1.05, 2.1)]
            elif f == 2: [a.rect(x + 20 + 100 * k, y + 104, x + 86 + 100 * k, y + 136, 0x9fb5aa, 10) for k in range(3)]
            else: pig(a, x + 155, y + 86, 52, 0xb8ccc2, 0x82968c)
            a.text(t, x + 10, y + 16, 16, W, al='l'); a.oval(x + 296, y + 16, 5, None, 0xff3b30)
    board('scr_cctv', 640, 360, 0, cctv)
    def queue(a): a.rect(0, 0, 560, 340, 0x0b120f); a.text('NOW SERVING', 280, 44, 40, GD); a.text('047', 280, 150, 170, 0xff4a30); a.rect(20, 236, 540, 240, GD); a.text('YOU ARE 912', 280, 286, 52, 0x7dffb0)
    board('scr_queue', 560, 340, 0, queue)
    def cheque(a): a.rect(0, 0, 1200, 520, 0xe6f2dc); a.rect(16, 16, 1184, 504, None, 0, 0x2a7a4a, 6); [a.arc(600, 260, 200 + 26 * i, 100 + 14 * i, 0, 360, 0xcfe4c2, 5) for i in range(12)]; a.text('BRICKVILLE BANK', 60, 76, 56, G, al='l'); a.text('NO. 0001', 1140, 70, 34, 0x555555, al='r'); a.text('PAY TO:', 60, 196, 38, 0x555555, al='l'); a.text('BRUTUS', 260, 190, 76, 0x1a2f7a, al='l'); a.rect(840, 150, 1140, 236, W, 0, 0x2a7a4a, 4); a.text('$1.00', 990, 194, 64, K); a.line([(60, 236), (800, 236)], 0x555555, 3); a.text('ONE WHOLE DOLLAR', 60, 312, 58, 0x1a2f7a, al='l'); a.line([(60, 350), (1140, 350)], 0x555555, 3); a.text('FOR: BENDING OUR DOOR BACK', 60, 432, 38, 0x333333, al='l'); a.line([(760, 446), (1140, 446)], 0x555555, 3); a.line([(790, 430), (830, 390), (850, 440), (900, 386), (930, 436), (1000, 400), (1100, 424)], 0x1a2f7a, 5)
    board('bank_cheque', 1200, 520, 0, cheque)
    def vault(a): a.rect(0, 0, 500, 380, 0xffd23f); a.rect(12, 12, 488, 368, None, 0, K, 6); a.text('VAULT', 250, 70, 84, K); [a.text(t, 250, 144 + i * 54, 34, K, 440) for i, t in enumerate(('1. DO NOT LEAN ON DOOR', '2. DO NOT LICK THE GOLD', '3. CODE IS NOT 1234', '4. IT IS NOT 4321'))]
    board('bank_vault', 500, 380, 0, vault, .3)
    def bill(a): a.rect(0, 0, 420, 180, 0xb9dcae); a.rect(8, 8, 412, 172, None, 6, 0x2a7a3a, 4); a.oval(210, 90, 56, 64, 0xdcefd4, 0x2a7a3a, 3); pig(a, 214, 92, 34, 0x6aa86a, 0x3f7d48); [a.text('100', x, y, 36, 0x1f5f2e) for x, y in ((56, 38), (364, 142), (364, 38), (56, 142))]
    board('bank_note', 420, 180, 0, bill)
    def slip(a): a.text('DEPOSIT SLIP', 150, 40, 36, G); [a.line([(24, 100 + 44 * i), (276, 100 + 44 * i)], 0x888888, 2) for i in range(6)]; a.text('AMOUNT: TINY', 24, 84, 22, 0x333333, al='l'); a.text('SIGN HERE', 24, 340, 20, 0x888888, al='l')
    board('bank_slip', 300, 380, W, slip)


def police():
    N, S = 0x1c3f7a, 0xdfe6ee
    def wanted(a): a.rect(20, 20, 580, 830, None, 0, 0x5a3a1c, 6); a.text('WANTED', 300, 100, 124, 0x3a2412, 520); a.text('THE PIZZA THIEF', 300, 186, 50, 0x3a2412, 520); a.rect(110, 226, 490, 586, 0xcdb88c, 0, 0x5a3a1c, 4); a.rect(210, 440, 390, 584, 0x2a2420, 40); a.rect(222, 296, 378, 452, 0x2a2420, 22); [a.oval(300 + 26 * k, 292 + 10 * abs(k), 34, None, 0x2a2420) for k in range(-3, 4)]; a.text('?', 300, 378, 110, 0xcdb88c); slice_(a, 440, 512, 44); a.text('LAST SEEN: CHEWING', 300, 640, 44, 0x3a2412, 520); a.text('REWARD', 300, 712, 56, 0x8c1c1c); a.text('1 SLICE (COLD)', 300, 776, 50, 0x8c1c1c, 520)
    board('pol_wanted', 600, 850, 0xe6d3a6, wanted, 1.0)
    def wanted2(a): a.rect(20, 20, 580, 830, None, 0, 0x5a3a1c, 6); a.text('WANTED', 300, 100, 124, 0x3a2412, 520); a.text('FOR LOUD COOING', 300, 186, 48, 0x3a2412, 520); a.rect(110, 226, 490, 586, 0xcdb88c, 0, 0x5a3a1c, 4); a.oval(310, 450, 110, 80, 0x7d8794); a.oval(230, 350, 50, None, 0x8f9aa8); a.rect(200, 382, 262, 440, 0x8f9aa8, 14); a.poly([(186, 346), (150, 362), (188, 372)], 0xe0a030); a.oval(222, 342, 13, None, 0xff7a1a); a.oval(221, 342, 6, None, K); a.poly([(400, 430), (478, 400), (470, 470), (404, 486)], 0x5c6672); [a.line([(290 + 40 * k, 526), (286 + 40 * k, 566)], 0xd8703a, 9) for k in (0, 1)]; a.text('ALIAS: GARY', 300, 640, 50, 0x3a2412, 520); a.text('ARMED WITH', 300, 716, 46, 0x8c1c1c); a.text('BREAD', 300, 778, 62, 0x8c1c1c)
    board('pol_wanted2', 600, 850, 0xe6d3a6, wanted2, 1.0)
    def case(a):                                                                  # the crime board: photos, notes, red string
        rnd = random.Random(12); a.rect(0, 0, 1400, 860, 0xb98a58); [a.oval(rnd.randrange(1400), rnd.randrange(860), rnd.uniform(2, 5), None, rnd.choice((0xa67a4a, 0xcba06c, 0x9a6e42))) for _ in range(1500)]; P = {}
        def photo(k, x, y, f, t): a.rect(x + 7, y + 9, x + 207, y + 239, 0x8a6238); a.rect(x, y, x + 200, y + 230, W); a.rect(x + 12, y + 12, x + 188, y + 176, 0xb8c8d4); f(x + 100, y + 112); a.rect(x + 2, y + 177, x + 198, y + 228, W); a.text(t, x + 100, y + 204, 25, K, 184); P[k] = (x + 100, y + 6)
        def pza(x, y): slice_(a, x, y - 10, 46)
        photo('tony', 70, 60, lambda x, y: head(a, x, y - 14, 44, **{**TONY, 'hat': None}), 'VICTIM'); photo('pizza', 390, 40, pza, 'EXHIBIT A'); photo('brut', 1130, 60, lambda x, y: head(a, x, y - 8, 44, **BRUTUS), '"I WAS LIFTING"'); photo('bix', 800, 310, lambda x, y: head(a, x, y - 6, 46, **BIX), 'TOO SHORT?'); photo('vo', 90, 480, lambda x, y: head(a, x, y - 6, 44, **VO), 'SAW NOTHING'); photo('gary', 1140, 520, lambda x, y: (a.oval(x + 8, y + 16, 40, 30, 0x7d8794), a.oval(x - 26, y - 22, 20, None, 0x8f9aa8), a.poly([(x - 44, y - 24), (x - 64, y - 16), (x - 44, y - 12)], 0xe0a030), a.oval(x - 30, y - 26, 5, None, 0xff7a1a)), 'GARY (BIRD)')
        a.rect(660, 70, 900, 240, 0xfff3a8); a.text('CRUMBS', 780, 118, 40, 0xb3201f); a.text('= CLUE', 780, 166, 40, 0xb3201f); a.text('= LUNCH?', 780, 212, 32, K); P['note'] = (780, 78); a.rect(400, 380, 690, 640, 0xe7efe0); [a.line([(400, 420 + 50 * i), (690, 400 + 50 * i)], 0xc2ccb8, 11) for i in range(5)]; [a.line([(440 + 60 * i, 380), (455 + 60 * i, 640)], 0xc2ccb8, 11) for i in range(4)]; a.oval(560, 500, 40, None, None, 0xd22c2c, 7); a.text('X', 560, 502, 46, 0xd22c2c); P['map'] = (545, 388); a.rect(480, 690, 960, 810, W); a.text('WHO ATE IT??', 720, 750, 62, 0xd22c2c, 440); P['who'] = (720, 698)
        for u, v in (('tony', 'pizza'), ('pizza', 'note'), ('note', 'brut'), ('pizza', 'map'), ('map', 'bix'), ('bix', 'brut'), ('vo', 'map'), ('bix', 'gary'), ('map', 'who'), ('who', 'gary'), ('note', 'bix')): a.line([P[u], P[v]], 0xd22c2c, 5)
        for x, y in P.values(): a.oval(x + 3, y + 4, 11, None, 0x6a4a2a); a.oval(x, y, 11, None, 0xe03a2f); a.oval(x - 3, y - 3, 4, None, 0xffb0a8)
    board('pol_case', 1400, 860, 0, case)
    def week(a): a.rect(0, 0, 900, 620, 0xf7f9fb); a.rect(0, 0, 900, 90, N); a.text('CRIMES THIS WEEK', 450, 47, 62, W, 840); prices(a, 50, 150, 800, (('BAD PARKING', '14'), ('MISSING SLICES', '9'), ('LOUD DUMBBELLS', '31'), ('GOAT, INDOORS', '1'), ('SOLVED', '0.5')), 50, 0x23344e, 0xc22a22, 84); a.text('GREAT WORK, TEAM!', 450, 582, 38, 0x2a7a4a)
    board('pol_week', 900, 620, 0, week, .2)
    def month(a): a.grad(0, 0, 600, 750, 0x2f5da8, 0x14284e); a.rays(300, 330, 640, 0x386abb, 16); bust(a, 300, 350, 104, 0x24365e, **COP); a.rect(0, 560, 600, 750, 0x0f1c36); a.text('OFFICER OF THE MONTH', 300, 612, 46, 0xffd23f, 560); a.text('(ONLY OFFICER)', 300, 676, 40, W, 560)
    board('pol_month', 600, 750, 0, month)
    def rules(a): a.rect(0, 0, 600, 850, W); a.rect(0, 0, 600, 130, N); a.text('JAIL RULES', 300, 68, 88, W, 540); [(a.rect(36, 176 + i * 92, 92, 232 + i * 92, N, 8), a.text(str(i + 1), 64, 205 + i * 92, 38, W), a.text(t, 116, 206 + i * 92, 35, K, 450, al='l')) for i, t in enumerate(('NO DIGGING', 'NO BENDING THE BARS', 'BRUTUS: WE MEAN YOU', 'ONE PHONE CALL', 'NO ORDERING PIZZA', 'THE SPOON STAYS HERE', 'BE NICE. IT IS TINY.'))]
    board('pol_rules', 600, 850, 0, rules, .3)
    def map_(a):
        a.rect(0, 0, 1000, 700, 0xe9efe2); rnd = random.Random(6)
        for x0, x1, y0, y1, c in ((20, 300, 20, 300, 0xbfe0ae), (640, 980, 20, 300, 0xf3d3e6), (330, 610, 380, 640, 0xe6d7bd)): a.rect(x0, y0, x1, y1, c, 14)
        for y in (330, 660): a.line([(0, y), (1000, y)], W, 34); a.line([(0, y), (1000, y)], 0xf0c040, 3)
        for x in (315, 625): a.line([(x, 0), (x, 700)], W, 30)
        for x in range(30, 980, 62):
            for y in (270, 362): (300 < x < 330 or 610 < x < 640) or a.rect(x, y, x + 48, y + 34, rnd.choice((0xd8906a, 0xe6b878, 0x9ab4cc, 0xc8a0b8, 0xa8c49a)), 4)
        a.oval(470, 510, 54, None, 0x9fd0ea); a.oval(470, 510, 20, None, W); a.text('PLAZA', 470, 596, 26, 0x6a5a3a); a.text('FUNLAND', 810, 150, 46, 0xb03a80); a.text('PARK', 160, 160, 46, 0x3f7a3a); a.text('MAIN AVENUE', 470, 331, 20, 0x7a7a7a)
        for x, y, c in ((210, 286, 0xd22c2c), (520, 286, 0xd22c2c), (420, 286, 0xd22c2c), (690, 380, 0x1d70b8), (560, 480, 0xd22c2c), (880, 230, 0xf0a020), (120, 230, 0xf0a020), (250, 380, 0xd22c2c)): a.oval(x + 3, y + 4, 11, None, 0x9a9a90); a.oval(x, y, 11, None, c); a.oval(x - 3, y - 3, 4, None, W)
        a.rect(0, 0, 1000, 700, None, 0, N, 10); a.rect(20, 610, 300, 690, W, 8, N, 4); a.text('RED = MISSING SLICE', 34, 636, 20, 0xd22c2c, al='l'); a.text('BLUE = DONUTS', 34, 666, 20, 0x1d70b8, al='l')
    board('pol_map', 1000, 700, 0, map_, .2)
    def db(a): a.rect(0, 0, 640, 400, 0x0d1a30); a.rect(0, 0, 640, 44, 0x24508f); a.text('BRICKVILLE P.D.  SUSPECT FILE', 18, 23, 24, W, al='l'); a.rect(24, 66, 234, 306, 0x8fa6c4, 6); a.rect(60, 236, 198, 306, 0xd98a2a, 14); head(a, 129, 176, 58, **BIX); [a.text(t, 260, 84 + 38 * i, 25, 0xbfe0ff if i % 2 == 0 else W, 360, al='l') for i, t in enumerate(('NAME: BIX', 'HEIGHT: BARELY', 'JOB: "SOON"', 'KNOWN FOR: CRUMBS', 'ALIBI: "ASLEEP"', 'RISK: SLIPPERY'))]; a.rect(24, 330, 616, 380, 0xb3201f, 8); a.text('STATUS: PROBABLY HIM', 320, 356, 30, W)
    board('scr_police', 640, 400, 0, db)
    def radar(a):
        a.rect(0, 0, 640, 400, 0x04140c); [a.oval(320, 200, r, None, None, 0x1f7a48, 2) for r in (50, 100, 150, 190)]; [a.line([(320 - 300 * math.cos(q), 200 - 300 * math.sin(q)), (320 + 300 * math.cos(q), 200 + 300 * math.sin(q))], 0x12492c, 2) for q in (0, .785, 1.57, 2.356)]
        for i in range(22): t = -.9 - i * .035; a.poly([(320, 200), (320 + 190 * math.cos(t), 200 + 190 * math.sin(t)), (320 + 190 * math.cos(t - .04), 200 + 190 * math.sin(t - .04))], mixc((60, 255, 140), (4, 20, 12), i / 22))
        [(a.oval(x, y, 7, None, 0x8dffb8), a.text(t, x + 14, y, 18, 0x8dffb8, al='l')) for x, y, t in ((390, 120, 'CAR 1'), (230, 260, 'DONUTS'), (430, 280, 'GOAT'))]; a.text('UNIT 1 OF 1', 20, 26, 22, 0x8dffb8, al='l')
    board('scr_radar', 640, 400, 0, radar)
    def prints(a):
        a.text('FINGERPRINT CARD', 350, 40, 42, N); a.text('NAME: BRUTUS', 30, 90, 26, K, al='l')
        for i in range(10):
            x, y = 80 + 135 * (i % 5), 200 + 180 * (i // 5); a.rect(x - 62, y - 82, x + 62, y + 82, None, 0, 0x444444, 2)
            for r in range(6): a.arc(x, y + 10, 9 + 9 * r, 12 + 11 * r, 180 + 8 * r, 360 - 6 * r, 0x2a2f3a, 4); a.line([(x - 9 - 9 * r, y + 10), (x - 9 - 8 * r, y + 34 + 4 * r)], 0x2a2f3a, 4)
        a.text('(HE BROKE THE SCANNER)', 350, 480, 26, 0xb3201f)
    board('pol_prints', 700, 510, W, prints, .3)
    def donut(a): a.text('DONUT LOG', 200, 50, 56, N, 370); [(a.text(t, 24, 120 + 50 * i, 30, K, al='l'), a.text(n, 376, 120 + 50 * i, 30, 0xb3201f, al='r')) for i, (t, n) in enumerate((('MON', '6'), ('TUE', '9'), ('WED', '14'), ('THU', 'LOST COUNT'), ('FRI', 'EVIDENCE')))]; a.oval(200, 440, 72, None, 0xd98f4a); a.oval(200, 436, 66, None, 0xff8fb8); a.oval(200, 440, 24, None, 0xfff6dc); [a.rect(200 + 46 * math.cos(q) - 7, 438 + 46 * math.sin(q) - 3, 200 + 46 * math.cos(q) + 7, 438 + 46 * math.sin(q) + 3, c, 3) for q, c in zip((0, .7, 1.4, 2.2, 2.9, 3.6, 4.4, 5.2, 5.8), (W, 0xffd23f, 0x3a86ff, W, 0x2a9d8f, 0xffd23f, W, 0x3a86ff, 0xffd23f))]
    board('pol_donut', 400, 540, 0xfff6dc, donut, .4)


def laundry():
    T, P_, D = 0x18b3b0, 0xff5fa2, 0x0f4a5a
    def poster(a):
        a.grad(0, 0, 600, 850, 0x8ff0ea, 0xffb8d8); a.rect(140, 300, 460, 690, W, 26, D, 6); a.rect(164, 324, 436, 386, 0xe8f2f4, 10); [a.oval(196 + 36 * i, 355, 12, None, (P_, T, 0xffd23f)[i]) for i in range(3)]; a.oval(300, 530, 124, None, 0xc8d8de, D, 6); a.oval(300, 530, 98, None, 0x4ab8dc); [a.oval(300 + 60 * math.cos(q), 540 + 46 * math.sin(q), 30, None, c) for q, c in ((.2, P_), (1.6, 0xffd23f), (2.8, W), (4.2, 0xff7a3a), (5.4, 0x7a4ac0))]; rnd = random.Random(3)
        for _ in range(46): x, y, r = rnd.randrange(20, 580), rnd.randrange(200, 820), rnd.uniform(8, 30); (120 < x < 480 and 280 < y < 710) or (a.oval(x, y, r, None, 0xe8fbff), a.oval(x - r * .3, y - r * .3, r * .28, None, W))
        a.text('BUBBLES', 300, 96, 130, P_, 540, out=W, ow=8); a.text('FIX EVERYTHING', 300, 200, 58, D, 520); a.text('(EXCEPT RENT)', 300, 780, 44, D, 480)
    board('lau_poster', 600, 850, 0, poster)
    def rules(a): a.rect(0, 0, 600, 850, 0xe6fbfa); a.rect(0, 0, 600, 130, T); a.text('LAUNDRY RULES', 300, 68, 70, W, 540); [(a.oval(66, 204 + i * 92, 28, None, P_), a.text(str(i + 1), 66, 204 + i * 92, 34, W), a.text(t, 112, 204 + i * 92, 33, D, 460, al='l')) for i, t in enumerate(('EMPTY YOUR POCKETS', 'NO PETS IN THE DRYER', 'NO FRIENDS IN THE DRYER', 'ONE SPOON OF SOAP. ONE.', 'STAY AWAKE', 'WEAR SOMETHING', 'MACHINE 6 BITES'))]
    board('lau_rules', 600, 850, 0, rules)
    def price(a): a.rect(0, 0, 900, 560, D); a.rect(14, 14, 886, 546, None, 16, P_, 7); a.text('PRICES', 450, 78, 88, 0x7dfcf4); prices(a, 70, 176, 760, (('WASH', '$2.00'), ('BIG WASH (BRUTUS)', '$9.00'), ('DRY', '$1.00'), ('LOSING A SOCK', 'FREE')), 56, W, 0xffd23f, 82); a.text('COINS ONLY. NO BUTTONS.', 450, 510, 34, 0xff9cc8, 760)
    board('lau_price', 900, 560, 0, price)
    def lost(a): a.rect(0, 0, 900, 260, 0xffd23f); a.rect(12, 12, 888, 248, None, 0, D, 6); a.text('LOST SOCKS', 450, 88, 116, D, 820); a.text('412 LOST - 3 FOUND - 0 PAIRS', 450, 192, 48, 0xb0286a, 820)
    board('lau_lost', 900, 260, 0, lost)
    def change(a): a.grad(0, 0, 500, 700, 0xff7ab4, 0xd83a82); a.text('CHANGE', 250, 84, 110, W, 460); a.text('BILLS IN, COINS OUT', 250, 160, 36, 0xffe8f2, 440); [coin(a, 110 + 70 * i, 260 + 26 * (i % 2), 40) for i in range(5)]; a.rect(60, 380, 440, 470, 0x14202a, 12); a.text('MOSTLY WORKS', 250, 426, 40, 0x7dff9a, 340); a.text('PLEASE DO NOT SHAKE', 250, 540, 34, W, 440); a.text('(BRUTUS: PLEASE)', 250, 596, 34, 0xffe600, 440)
    board('lau_change', 500, 700, 0, change)
    def soap(i, name, c, c2, tag):
        def f(a): a.grad(0, 0, 300, 400, c, c2); a.rays(150, 210, 300, mixc(rgb(c), (255, 255, 255), .25), 14); a.oval(150, 110, 134, 62, W); a.text(name, 150, 112, 62, c2, 236); [a.oval(x, y, r, None, 0xe8fbff) for x, y, r in ((80, 250, 38), (150, 280, 52), (226, 246, 34), (190, 210, 22), (110, 206, 18))]; a.rect(0, 340, 300, 400, c2); a.text(tag, 150, 371, 27, W, 280)
        board('soap%d' % i, 300, 400, 0, f)
    for i, q in enumerate((('FOAMY', 0xff8a3a, 0xc8401a, 'SMELLS LIKE EFFORT'), ('SPLOOSH', 0x3ab0ff, 0x1a4fa8, '99% BLUE'), ('SUDZILLA', 0x7ad84a, 0x1f7a3a, 'TOO MUCH IS TOO MUCH'), ('PUFF', 0xff8ac8, 0xa8307a, 'SOFT AS BIX'))): soap(i + 1, *q)
    def panel(a): a.rect(0, 0, 400, 80, 0x1c2a34); a.rect(16, 14, 130, 66, 0x062018, 6); a.text('0:38', 73, 41, 40, 0x5dffb0); [a.rect(150 + 50 * i, 24, 188 + 50 * i, 56, c, 8) for i, c in enumerate((T, P_, 0xffd23f, 0xe8eef2))]; a.oval(372, 40, 18, None, 0xe03a2f)
    board('lau_panel', 400, 80, 0, panel)


def barber():
    M_, D = 0x8fe0c8, 0x16302a
    def face(a, x, y, s, skin, hair, k):
        """One hairdo of the chart: k picks the cut."""
        head(a, x, y, s, skin=skin, hair=None, mood='flat' if k % 3 == 2 else 'smile'); H = lambda x0, y0, x1, y1, r=.1: a.rect(x + x0 * s, y + y0 * s, x + x1 * s, y + y1 * s, hair, r * s)
        if k == 0: H(-1.05, -1.5, 1.05, -.62)                                      # flat top
        elif k == 1: [a.oval(x + q * s * .42, y - s * (1.05 + .12 * (2 - abs(q))), s * .42, None, hair) for q in range(-2, 3)]          # mop
        elif k == 2: [a.poly([(x + (q - .14) * s, y - s * .9), (x + q * s, y - s * (1.9 - abs(q) * .5)), (x + (q + .14) * s, y - s * .9)], hair) for q in (-.45, -.22, 0, .22, .45)]; H(-.5, -1.05, .5, -.8)
        elif k == 3: a.arc(x, y - s * .78, s * .9, s * .26, 180, 360, W, s * .07)                                        # bald, with a shine
        elif k == 4: H(-1.08, -1.2, 1.08, -.45, .3); H(-1.12, -.9, -.78, 1.0); H(.78, -.9, 1.12, 1.0)
        elif k == 5: H(-1.05, -1.18, 1.05, -.7); a.poly([(x - s, y - s * .9), (x + s * 1.35, y - s * 1.75), (x + s, y - s * .7)], hair)
        elif k == 6: a.oval(x, y - s * .75, s * 1.4, s * 1.1, hair); a.rect(x - s * .98, y - s * .62, x + s * .98, y + s * .2, skin); [(a.oval(x + q * s * .38, y - s * .02, s * .19, s * .23, W), a.oval(x + q * s * .36, y, s * .1, s * .13, K)) for q in (-1, 1)]
        elif k == 7: H(-1.05, -1.2, 1.05, -.72); H(-.2, -1.6, .2, -1.1)
        else: H(-1.1, -1.25, 1.1, -.34, .5); H(-1.1, -.6, -.85, .5); H(.85, -.6, 1.1, .5)
    def styles(a):
        a.rect(0, 0, 900, 1150, 0xf4f1ea); a.rect(0, 0, 900, 150, D); a.text('PICK A HEAD', 450, 78, 104, M_, 820); N_ = (('THE BRICK', 0xdfa06a, 0xe3c46a), ('THE MOP', 0xd9a27c, 0x4a2c1c), ('THE FENCE', 0xf2cfb4, 0x39c85a), ('THE EGG', 0xe3a67c, 0x2b1a10), ('THE CURTAIN', 0xeebb94, 0xa8431f), ('THE WAVE', 0xd98a4f, 0xffd76a), ('THE CLOUD', 0x6e4630, 0x17100d), ('THE HANDLE', 0xf5d6b8, 0x2a2024), ('THE BOWL', 0xf3cda9, 0xb5562a))
        for i, (n, s_, h) in enumerate(N_): x, y = 160 + 290 * (i % 3), 330 + 320 * (i // 3); a.rect(x - 130, y - 160, x + 130, y + 140, (0xcdeee2, 0xffe2c4, 0xd6e2f4)[(i + i // 3) % 3], 18); a.rect(x - 78, y + 70, x + 78, y + 96, (0x3a6ea8, 0xc85a3a, 0x3f8f6a)[i % 3], 10); face(a, x, y + 4, 56, s_, h, i); a.rect(x - 130, y + 94, x + 130, y + 140, D, 12); a.text(n, x, y + 117, 30, W, 230)
    board('bar_styles', 900, 1150, 0, styles)
    def price(a): a.rect(0, 0, 800, 640, D); a.rect(16, 16, 784, 624, None, 0, M_, 5); a.text('SHARP CUTS', 400, 82, 92, M_, 700); a.rect(70, 140, 730, 145, M_); prices(a, 70, 200, 660, (('HAIRCUT', '$12'), ('BEARD', '$8'), ('BALD (POLISH)', '$2'), ('FIXING YOUR OWN CUT', '$40'), ('LISTENING TO YOU', 'FREE')), 46, W, 0xffd23f, 78); a.text('NO REFUNDS. HAIR GROWS.', 400, 586, 32, M_, 660)
    board('bar_price', 800, 640, 0, price)
    def retro(a):
        a.rect(0, 0, 600, 850, 0xf6ead0); [a.poly([(300, 420), (300 + 900 * math.cos(q), 420 + 900 * math.sin(q)), (300 + 900 * math.cos(q + .16), 420 + 900 * math.sin(q + .16))], 0xa8dcc8) for q in [k * .3307 for k in range(19)]]; a.oval(300, 430, 210, None, 0xf6ead0, D, 8)
        for s_ in (-1, 1): a.line([(300 - s_ * 100, 300), (300 + s_ * 74, 520)], 0x8a98a2, 24); a.oval(300 + s_ * 98, 552, 42, None, None, 0xb3202c, 16)
        a.oval(300, 430, 14, None, D); a.text('LOOK SHARP', 300, 106, 104, 0xb3202c, 540, out=0xf6ead0, ow=8); a.text('OR AT LEAST SHORTER', 300, 734, 46, D, 540, out=0xf6ead0, ow=7); a.text('EST. 1998', 300, 796, 36, 0xb3202c, out=0xf6ead0, ow=6)
    board('bar_retro', 600, 850, 0, retro)
    def before(a):
        a.rect(0, 0, 900, 600, 0xf4f1ea); a.rect(0, 0, 450, 600, 0xb8c0c4); a.rect(450, 0, 900, 600, M_)
        for x, t, h in ((225, 'BEFORE', 1), (675, 'AFTER', 0)): a.rect(x - 150, 430, x + 150, 600, 0xd98a2a if h else 0x1f3a5f, 40); face(a, x, 300, 96, 0xd9a27c, 0x4a2c1c, 1 if h else 3); a.rect(x - 130, 500, x + 130, 568, K, 10); a.text(t, x, 535, 50, W)
        a.rect(447, 0, 453, 600, W); a.text('SAME GUY. WE CHECKED.', 450, 50, 46, D, 800)
    board('bar_before', 900, 600, 0, before)
    def champ(a): a.grad(0, 0, 700, 520, 0x24508f, 0x122a4e); [a.rect(40 + 90 * i, 330 - (i * 37 % 60), 110 + 90 * i, 520, 0x0d1c34, 20) for i in range(7)]; bust(a, 300, 230, 78, 0xf4f1ea, **BARB); a.poly([(460, 170), (600, 170), (580, 290), (550, 320), (510, 320), (480, 290)], 0xffc93a); a.rect(514, 316, 546, 372, 0xe0a020); a.rect(476, 368, 584, 396, 0xe0a020, 5); [a.line([(496 + 14 * i, 190), (496 + 14 * i, 236)], 0x9a6a10, 6) for i in range(6)]; a.rect(492, 184, 578, 200, 0x9a6a10, 3); a.rect(0, 440, 700, 520, W); a.text('COMB OF THE YEAR, 1998', 350, 481, 42, K, 640)
    board('bar_champ', 700, 520, 0, champ)
    def license(a): a.rect(14, 14, 686, 486, None, 0, 0xb08a3a, 8); a.rect(28, 28, 672, 472, None, 0, 0xb08a3a, 2); a.text('CERTIFICATE', 350, 92, 70, D); a.text('THIS PERSON MAY HOLD SCISSORS', 350, 176, 34, 0x333333, 600); a.text('NEAR YOUR FACE', 350, 224, 34, 0x333333); a.text('BRICKVILLE SCHOOL OF HAIR', 350, 300, 32, D, 560); a.oval(350, 390, 48, None, 0xc8202a); a.star(350, 390, 34, 0xffd23f); a.line([(90, 420), (240, 420)], 0x555555, 3); a.line([(460, 420), (610, 420)], 0x555555, 3)
    board('bar_license', 700, 500, 0xfbf5e4, license)
    for i, (n, c, c2) in enumerate((('GLOOP', 0x2a9d8f, 0x14504a), ('BRISTLE', 0xc8401a, 0x6a1c0a), ('MANE', 0xe0a020, 0x7a4a08))):
        def lab(a, n=n, c=c, c2=c2): a.rect(0, 0, 300, 220, 0xf6ead0); a.rect(8, 8, 292, 212, None, 0, c2, 6); a.text(n, 150, 84, 76, c, 250); a.text('HAIR TONIC', 150, 146, 34, c2); a.text('(PROBABLY)', 150, 184, 24, c2)
        board('tonic%d' % (i + 1), 300, 220, 0, lab)


def main(): bank(); police(); laundry(); barber()


if __name__ == '__main__': main()
