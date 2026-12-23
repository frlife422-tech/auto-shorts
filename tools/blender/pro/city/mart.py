"""Brick Mart: produce, four aisles of labelled goods, dairy wall, freezers, two checkouts, stock room with a roll-up door."""
from .props import *

VIEWS = {'front': ((7.6, 1.7, 1.95), (5.9, 11.0, 1.35), 16, 16 / 9), 'aisle': ((7.62, 13.6, 1.75), (7.35, 3.0, 1.35), 17, 16 / 9), 'check': ((7.7, 6.2, 2.0), (13.4, 1.9, 0.95), 16, 16 / 9), 'stock': ((14.1, 15.5, 1.95), (6.0, 18.9, 1.15), 16, 16 / 9), 'duo': ((7.65, 1.3, 1.5), (7.45, 6.0, 1.4), 18.5, 9 / 16)}
DUO = [('brutus', 'Idle_Talking_Loop', 20, (6.85, 5.75, 0), 6, 'happy', (0, 0)), ('bix', 'Idle_Talking_Loop', 46, (8.45, 5.6, 0), -8, 'smug', (-0.3, 0.2))]
X0, X1, Y0, YN, H = 0.32, 14.68, 0.32, 14.6, 3.8


def gondola(P, x, y0, y1, fams, rnd, h=1.75, dep=0.46, ends=('promo1', 'promo2')):
    """Double-sided aisle shelving along y, price rails, end caps stacked with one product."""
    d = mats(); b = P.B('gondola'); L = y1 - y0; w = d['whiteP']; gr = d['green']; b.bz(x - 0.02, x + 0.02, y0, y1, 0, h, w, 0); Zs = [0.16, 0.54, 0.92, 1.3]
    b.bz(x - dep - 0.02, x + dep + 0.02, y0, y1, 0, 0.12, gr, 0.006); b.bz(x - 0.05, x + 0.05, y0, y1, h, h + 0.05, gr, 0.01); g = Goods(P, 'goods')
    for s in (-1, 1):
        for i, z in enumerate(Zs):
            dp = dep if i == 0 else dep - 0.06; b.bz(*sorted((x + s * 0.02, x + s * dp)), y0, y1, z - 0.03, z, w, 0.003); b.bz(*sorted((x + s * dp, x + s * (dp + 0.014))), y0, y1, z - 0.055, z + 0.004, gr if i % 2 else d['yellow'], 0)
            for k in range(int(L / 0.42)): b.box((x + s * (dp + 0.016), y0 + 0.25 + 0.42 * k, z - 0.026), (0.004, 0.085, 0.042), d['paper'], 0)
            for k in range(int(L / 1.25)): yy = y0 + 1.25 * k; g.row((x + s * dp, yy + (0.02 if s > 0 else 1.23), z + 0.001), 90 * s, 1.21, fams[(k + i + (2 if s > 0 else 0)) % len(fams)], rnd, hmax=0.33, gap=0.03, deep=2)
        for k in range(int(L / 1.25) + 1): b.bz(*sorted((x + s * 0.02, x + s * 0.05)), min(y1, y0 + 1.25 * k) - 0.015, min(y1, y0 + 1.25 * k) + 0.015, 0.12, h, d['greyp'], 0)
    for yy, s, img in ((y0, -1, ends[0]), (y1, 1, ends[1])):
        a, c = sorted((yy, yy + s * 0.42)); b.bz(x - 0.46, x + 0.46, a, c, 0, 0.12, gr, 0.006); f = rnd.choice(fams)[0]; k = rnd.randrange(8)
        for z in (0.16, 0.56, 0.96): b.bz(x - 0.45, x + 0.45, a, c, z - 0.03, z, w, 0.003); b.bz(x - 0.45, x + 0.45, *sorted((yy + s * 0.42, yy + s * 0.434)), z - 0.055, z + 0.004, d['yellow'], 0)
        for z in (0.16, 0.56, 0.96):
            g.at((x - 0.44 if s < 0 else x + 0.44, yy + s * 0.42, z + 0.001), 0 if s < 0 else 180); W_, D_, H_ = SIZE[f]; n = int(0.88 / (W_ + 0.008)); [g.pack(f, k, 0.44 + (q - (n - 1) / 2) * (W_ + 0.008), 0.02 + r * (D_ + 0.01), 0, min(1, 0.36 / H_), rnd.uniform(-0.04, 0.04)) for q in range(n) for r in range(2)]
        P.pic(img, (x, yy + s * 0.12, 1.62), 0.62, 0.87, 0 if s < 0 else 180, frame=d['yellow']); [b.bar((x + q * 0.28, yy + s * 0.13, 0.9), (x + q * 0.28, yy + s * 0.13, 1.2), 0.01, d['chrome'], 6) for q in (-1, 1)]
    P.put(b); g.done(); [P.snap('stand', (x + s * 0.95, (y0 + y1) / 2, 0), -90 * s, note='shelf') for s in (-1, 1)]


def basket(b, x, y, z, top, i, w=0.46, l=0.32, h=0.24):
    """Hand basket: slatted tapering sides, thick rim, two wire handles (folded unless it is the top one)."""
    d = mats(); m = d['green'] if i % 4 != 2 else d['red']; b.box((x, y, z + 0.006), (w * 0.82, l * 0.78, 0.012), m, 0.004)
    for s in (-1, 1):
        for n, (A, B_) in enumerate((((w * 0.41, l * 0.39), (w * 0.5, l * 0.5)), ((w * 0.41, l * 0.39), (w * 0.5, l * 0.5)))):
            k = 9 if n == 0 else 6
            for j in range(k):
                t = j / (k - 1) * 2 - 1; p, q = ((x + t * A[0], y + s * A[1], z), (x + t * B_[0], y + s * B_[1], z + h)) if n == 0 else ((x + s * A[0], y + t * A[1], z), (x + s * B_[0], y + t * B_[1], z + h)); b.bar(p, q, 0.008, m, 6)
        for f, r in ((0.5, 0.006), (1.0, 0.012)): e = 0.82 + 0.18 * f; g = 0.78 + 0.22 * f; b.box((x, y + s * l * g / 2, z + h * f), (w * e + 0.02, r * 1.8, r * 2.4), m, 0.003); b.box((x + s * w * e / 2, y, z + h * f), (r * 1.8, l * g + 0.02, r * 2.4), m, 0.003)
        yh = 0.03 if top else l * 0.5; b.pipe([(x - w * 0.5, y + s * 0.02, z + h), (x - w * 0.34, y + s * yh, z + h + (0.13 if top else 0.012)), (x + w * 0.34, y + s * yh, z + h + (0.13 if top else 0.012)), (x + w * 0.5, y + s * 0.02, z + h)], 0.006, d['chrome'], 6)


def cart(P, loc, rz, load=0, seed=1, nest=0):
    """Shopping trolley: wire basket, child seat, handle, castors."""
    d = mats(); k = 'cart'
    if k not in IN.SRC:
        b = Batch(k); m = d['chrome']; P0 = [(-0.24, -0.4), (0.24, -0.4), (0.29, 0.42), (-0.29, 0.42)]
        for z, s in ((0.52, 0.86), (0.66, 0.92), (0.8, 0.96), (0.94, 1.0)): q = [(x * s, y * s, z) for x, y in P0]; b.pipe(q + q[:1], 0.007 if z < 0.9 else 0.011, m, 6)
        for a, c in zip(P0, P0[1:] + P0[:1]):
            n = 7 if abs(a[1] - c[1]) > 0.5 else 5
            for i in range(n): t = i / n; x, y = a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t; b.bar((x * 0.86, y * 0.86, 0.52), (x, y, 0.94), 0.004, m, 5)
        [b.bar((-0.22, y, 0.52), (0.22, y, 0.52), 0.004, m, 5) for y in np.linspace(-0.33, 0.33, 11)]; [b.bar((x, -0.34, 0.52), (x, 0.36, 0.52), 0.004, m, 5) for x in np.linspace(-0.2, 0.2, 5)]
        for s in (-1, 1): b.pipe([(s * 0.27, 0.42, 0.94), (s * 0.27, 0.5, 1.02)], 0.012, m, 8); b.pipe([(s * 0.25, 0.4, 0.92), (s * 0.27, 0.42, 0.2), (s * 0.27, 0.4, 0.13), (s * 0.2, -0.42, 0.13)], 0.013, m, 8); [(b.cyl((s * x, y, 0.055), 0.055, 0.03, d['blackrub'], 14, 'x'), b.box((s * x, y, 0.1), (0.045, 0.05, 0.06), m, 0.004)) for x, y in ((0.27, 0.38), (0.2, -0.4))]
        b.cyl((0, 0.5, 1.02), 0.02, 0.58, d['green'], 14, 'x'); b.box((0, 0.36, 0.8), (0.42, 0.02, 0.14), d['green'], 0.006); IN.SRC[k] = b.done(link=False)
    o = P.copy(IN.SRC[k], loc, rz); o['movable'] = 1; o['nest'] = nest; P.snap('grab', tf(loc, rz)(0, 0.85, 1.02), rz, 1.02, note='cart')
    if load:
        rnd = random.Random(seed); g = Goods(P, 'cartload'); g.at((loc[0], loc[1], loc[2] + 0.53), rz)
        for i in range(load): f = rnd.choice((0, 1, 2, 5, 6, 7)); g.pack(f, rnd.randrange(8), -0.12 + 0.12 * (i % 3), -0.3 + 0.17 * (i // 3 % 4), 0.012 + 0.14 * (i // 12), 0.76, rnd.uniform(-0.7, 0.7))
        q = g.done(); q['movable'] = 1; q['held'] = 1


def checkout(P, x, y, n, rnd, open_=True):
    """Lane along y: belt, scanner, till, bagging end, lane light, sweets rack."""
    d = mats(); b = P.B('lane'); w = d['whiteP']; gr = d['green']; b.bz(x - 0.36, x + 0.36, y, y + 2.7, 0.08, 0.86, gr, 0.02); b.bz(x - 0.33, x + 0.33, y + 0.03, y + 2.67, 0, 0.08, d['dark'], 0); b.bz(x - 0.4, x + 0.4, y - 0.04, y + 2.74, 0.86, 0.92, d['steel'], 0.012); b.bz(x - 0.27, x + 0.27, y + 1.15, y + 2.64, 0.915, 0.928, d['blackrub'], 0.004); b.bz(x - 0.27, x + 0.2, y + 0.72, y + 1.1, 0.915, 0.93, d['dark'], 0.004); b.bz(x - 0.2, x + 0.12, y + 0.8, y + 1.02, 0.929, 0.933, d['led_r'], 0); [b.bz(x - 0.361 + q * 0.0, x - 0.359, y + 0.2, y + 2.5, 0.4, 0.5, d['yellow'], 0) for q in (0,)]; b.bz(x + 0.359, x + 0.362, y + 0.2, y + 2.5, 0.4, 0.5, d['yellow'], 0)
    b.bar((x + 0.3, y + 1.1, 0.92), (x + 0.3, y + 1.1, 2.45), 0.022, d['chrome'], 10); b.box((x + 0.3, y + 1.1, 2.6), (0.34, 0.34, 0.34), d['led_g'] if open_ else d['greyp'], 0.03); P.text(str(n), (x + 0.3, y + 0.925, 2.6), 0.26, w, 0, extrude=0.004); P.text(str(n), (x + 0.3, y + 1.275, 2.6), 0.26, w, 180, extrude=0.004)
    b.box((x, y + 1.9, 0.945), (0.5, 0.035, 0.035), d['yellow'], 0.004); [b.box((x - 0.12 + 0.24 * q, y + 0.3, 0.98), (0.2, 0.3, 0.1), d['card'], 0.01) for q in (0,)]; b.bar((x - 0.1, y + 0.1, 0.92), (x - 0.1, y + 0.1, 1.25), 0.008, d['chrome'], 6); [b.box((x + 0.02 * k, y + 0.12, 1.1), (0.012, 0.03, 0.3), d['plastic'], 0) for k in range(5)]
    P.put(b); register(P, (x + 0.2, y + 0.6, 0.92), 90); g = Goods(P, 'belt'); g.at((x, y + 1.2, 0.929), 90)
    if open_: [g.pack(f, k, 0.05 + 0.2 * i, rnd.uniform(-0.2, 0.08), 0, 0.95, rnd.uniform(-0.6, 0.6)) for i, (f, k) in enumerate(((5, 0), (0, 2), (2, 4)))]; [g.pack(f, k, 0.85 + 0.17 * i, rnd.uniform(-0.18, 0.05), 0, 0.95, rnd.uniform(-0.6, 0.6)) for i, (f, k) in enumerate(((1, 1), (7, 3), (6, 1)))]; g.done()['movable'] = 1
    P.snap('stand', (x + 1.0, y + 0.75, 0), 90, note=f'cashier {n}'); P.snap('stand', (x - 0.85, y + 0.9, 0), -90, note=f'pay {n}'); P.snap('stand', (x - 0.85, y + 2.2, 0), -90, note=f'queue {n}'); P.snap('put', (x, y + 1.6, 0.93), 0, 0.93)


def produce(P):
    d = mats(); b = P.B('produce'); rnd = random.Random(5); F = [plain('i_fr%d' % i, c, 0.35, coat=0.25, vary=0.12) for i, c in enumerate((0xd62828, 0xff8c1a, 0x86b817, 0xffd23f, 0x6b2d5c, 0xb8552d, 0x2f7d32, 0xf4f1de))]
    for j, y in enumerate((3.2, 5.4)):                                          # two sloping double stands
        b.bz(1.35, 3.75, y - 0.5, y + 0.5, 0, 0.55, d['wood'], 0.01)
        for s in (-1, 1):
            for i in range(4):
                b.push((1.67 + 0.6 * i, y + s * 0.27, 0.66), R=rotx(-s * 0.3) if s < 0 else rotx(-0.3)); k = (i + 4 * j + (2 if s > 0 else 0)) % 8; r = (0.052, 0.055, 0.055, 0.05, 0.045, 0.05, 0.05, 0.05)[k]; crate(b, 0, 0, 0, 0.56, 0.46, 0.17, d['woodl'], None); nx, ny = int(0.5 / (2 * r)), int(0.4 / (2 * r))
                for lv in range(2):
                    for a in range(nx - lv):
                        for c in range(ny - lv): b.ball((-0.25 + r + (a + 0.5 * lv) * 0.5 / nx + rnd.uniform(-0.005, 0.005), -0.2 + r + (c + 0.5 * lv) * 0.4 / ny, 0.12 + lv * r * 1.4 + rnd.uniform(0, 0.012)), r * rnd.uniform(0.93, 1.05), F[k], 10, 7, rnd.uniform(0.88, 1.0)); lv and b.box((-0.25 + r + (a + 0.5) * 0.5 / nx, -0.2 + r + (c + 0.5) * 0.4 / ny, 0.12 + 2.35 * r + 0.012), (0.008, 0.008, 0.018), d['woodd'], 0)
                b.box((0, -0.25 * 1.0, 0.1), (0.2, 0.006, 0.12), d['yellow'], 0.003); b.box((0, -0.254, 0.11), (0.12, 0.003, 0.05), d['red'], 0); b.pop()
    for i in range(3):                                                          # bananas on hooks, hanging scale, bag roll
        cx = 1.7 + 0.35 * i; b.bar((cx, 4.3, 0), (cx, 4.3, 1.5), 0.015, d['chrome'], 8) if i == 1 else None; b.bar((1.6, 4.3, 1.5), (2.5, 4.3, 1.5), 0.015, d['chrome'], 8) if i == 1 else None
        for k in range(7): a = -0.9 + 0.3 * k; pts = [(cx + 0.02 * math.sin(a), 4.3, 1.47), (cx + 0.09 * math.sin(a), 4.27, 1.4), (cx + 0.14 * math.sin(a), 4.22, 1.31), (cx + 0.15 * math.sin(a), 4.2, 1.22)]; b.pipe(pts, 0.021, F[3], 8)
    b.lathe((2.9, 4.3, 0), [(0.22, 0), (0.2, 0.03), (0.03, 0.06), (0.03, 0.9)], d['steel'], 18); b.box((2.9, 4.3, 0.98), (0.34, 0.34, 0.12), d['whiteP'], 0.02); b.box((2.9, 4.3, 1.06), (0.36, 0.36, 0.02), d['steel'], 0.006); b.box((2.9, 4.125, 0.98), (0.2, 0.006, 0.06), d['led_g'], 0)
    for i in range(5): b.ball((0.95 + 0.0 * i, 2.5 + 0.42 * i, 0.2), 0.2, plain('i_melon', 0x2f6b2a, 0.35, coat=0.2, vary=0.35), 18, 11, 0.92)
    for i in range(3): b.ball((0.75, 2.72 + 0.42 * i, 0.52), 0.19, plain('i_melon2', 0x7fae3a, 0.35, coat=0.2, vary=0.3), 18, 11, 0.95)
    b.bz(0.5, 1.2, 2.2, 4.5, 0, 0.03, d['woodl'], 0); P.put(b); P.text('FRESH-ISH', (0.345, 4.3, 2.75), 0.42, d['green'], 90, 'shop:W', extrude=0.02); P.snap('stand', (2.55, 2.15, 0), 180, note='produce')
    b = P.B('herbs'); b.bz(0.36, 0.85, 4.9, 8.0, 0, 0.5, d['green'], 0.01); b.bz(0.36, 0.8, 4.9, 8.0, 1.25, 1.29, d['whiteP'], 0.004); b.bz(0.34, 0.37, 4.9, 8.0, 0.5, 2.05, d['mirror'], 0); b.bz(0.36, 0.9, 4.9, 8.0, 2.02, 2.16, d['green'], 0.02); b.bz(0.5, 0.75, 5.0, 7.9, 2.012, 2.02, d['tube'], 0)
    for y in np.arange(5.05, 7.9, 0.24):
        for z in (0.5, 1.29):
            for x in (0.5, 0.72):
                if rnd.random() < 0.9: k = rnd.choice(('leaf', 'leaf2', 'basil')); [b.ball((x + rnd.uniform(-0.05, 0.05), y + rnd.uniform(-0.07, 0.07), z + 0.08 + rnd.uniform(0, 0.09)), rnd.uniform(0.045, 0.08), d[k], 8, 5, 0.8) for _ in range(6)]
    P.put(b, 'shop:W'); P.light('AREA', (0.68, 6.45, 1.98), 16, 0xf3fff2, 1.6, aim=(0.7, 6.45, 0))


def shop(P):
    d = mats(); R = P.room('shop', X0, X1, Y0, YN, H); g = d['green']; w = d['whiteP']; pale = plain('i_martw', 0xeef5f0, 0.7, bump=0.1); L = [(0, 0.25, g, 0.006), (0.25, 2.35, pale, 0), (2.35, 2.75 + 0.45, plain('i_martg', 0x2aa35c, 0.6), 0.012), (3.2, H, pale, 0)]; L2 = [(0, 0.25, g, 0.006), (0.25, H, pale, 0)]
    R.wall('W', L2, base=g); R.wall('E', L2, base=g); R.wall('N', L2, holes=[(12.2, 14.2, 0, 2.7)], base=g, t=0.07, case=d['steel'], switches=(11.9,)); rnd = random.Random(11)
    b = P.B('ribs'); b.bz(X0, X1, 0.3, 0.33, 3.26, H, pale, 0); P.put(b); a = P.B('floor'); tl = pbr('i_martfl', 'interior_tiles', 0.55, tint=0xf2f5f2, grey=True, dirt=0.1, dirt_h=0, rough=0.6); a.bz(X0, X1, Y0, YN + 0.1, -0.05, 0, tl, 0); [a.bz(x - 0.09, x + 0.09, 5.8, 13.0, 0, 0.0015, g, 0) for x in (4.35, 7.5, 10.65)]; [a.bz(9.2, 14.3, y - 0.04, y + 0.04, 0, 0.0015, d['yellow'], 0) for y in (5.25,)]; P.put(a)
    c = P.B('ceil'); c.bz(0.3, 14.7, 0.3, 14.7, H, H + 0.04, w, 0); [c.bz(x - 0.012, x + 0.012, 0.32, 14.6, H - 0.012, H, d['greyp'], 0) for x in np.arange(0.9, 14.6, 0.6)]; [c.bz(0.32, 14.68, y - 0.012, y + 0.012, H - 0.012, H, d['greyp'], 0) for y in np.arange(0.9, 14.6, 0.6)]
    for x in (2.7, 5.9, 9.1, 12.3): [tubes(P, c, x, y, H, 2.3, 'y', 105, 0xf2faff, 0.3) for y in (2.6, 6.6, 10.6)]
    ceiling_bits(c, [(4.3, 4.6), (10.7, 4.6), (4.3, 9.6), (10.7, 9.6)], H); ceiling_bits(c, [(7.5, 4.6), (7.5, 8.6)], H, 'vent')
    c.ball((7.5, 6.4, H - 0.1), 0.13, d['dark'], 18, 10); c.box((13.9, 0.9, H - 0.25), (0.12, 0.3, 0.12), w, 0.01); P.put(c, 'shop:C')
    for x, n, t in ((4.35, 1, 'CHIPS & REGRET'), (7.5, 2, 'CEREAL, SODA, HOPE'), (10.65, 3, 'CANS & CLEANING')):    # hanging aisle signs, two-sided
        q = P.B('aisle'); [q.bar((x + s * 0.75, 6.1, 3.0), (x + s * 0.75, 6.1, H), 0.006, d['chrome'], 6) for s in (-1, 1)]; q.box((x, 6.1, 2.78), (1.9, 0.05, 0.5), g, 0.015); [q.box((x + 0.7 * s, 6.1 + s * 0.014, 2.78), (0.36, 0.029, 0.4), d['yellow'], 0.01) for s in (-1, 1)]; P.put(q)
        for s, r in ((-1, 0), (1, 180)): P.text(str(n), (x + 0.7 * s, 6.1 + s * 0.031, 2.78), 0.34, d['dark'], r, extrude=0.003); P.text(t, (x - 0.22 * s, 6.1 + s * 0.028, 2.78), 1.3 / (0.72 * len(t)), w, r, extrude=0.003)
    F = [(1, 1, 7), (0, 0, 7), (5, 0), (2, 2, 3), (4, 3), (6, 6), (7, 0), (1, 5)]
    for i, (x, e) in enumerate(((2.75, ('promo1', 'promo3')), (5.93, ('promo1', 'promo2')), (9.08, ('promo2', 'promo1')), (12.2, ('promo3', 'promo2')))): gondola(P, x, 7.0, 12.0, [F[(q + 2 * i) % 8] for q in range(4)], rnd, ends=e)
    # dairy wall, freezers
    for i in range(3): drinks_fridge(P, (2.0 + 2.72 * i, YN - 0.02, 0), 0, 2.66, 2.3, 0.72, ((5,), (3, 5), (3, 4), (5, 3)) if i < 2 else ((5, 2), (5,), (2, 5), (5,)), random.Random(20 + i), 3, ('MILK & FRIENDS', 'CHEESE EMERGENCY', 'SODA. LOTS.')[i], 'green', 'shop:N', 4, open_=70 if i == 1 else 0)
    drinks_fridge(P, (X1 - 0.02, 8.2, 0), -90, 2.6, 2.3, 0.72, ((4,), (4, 0), (4,), (4, 1)), random.Random(31), 3, 'FROZEN STUFF', 'blue', 'shop:E', 4); drinks_fridge(P, (X1 - 0.02, 10.9, 0), -90, 2.6, 2.3, 0.72, ((4, 1), (4,), (0, 4), (4,)), random.Random(32), 3, 'COLD PIZZA', 'blue', 'shop:E', 4)
    produce(P); checkout(P, 10.0, 2.0, 1, rnd); checkout(P, 13.2, 2.0, 2, rnd, True)
    m = P.B('magrack'); m.at((11.2, 4.95, 0), 0)                               # magazines and sweets by the queue
    for i in range(3): m.push((0, -0.05 - 0.16 * i, 1.35 - 0.36 * i), R=rotx(math.radians(-16))); m.box((0, 0, 0), (1.35, 0.02, 0.34), d['iron'], 0.004); m.pop(); m.box((0, -0.12 - 0.16 * i, 1.2 - 0.36 * i), (1.35, 0.06, 0.03), d['iron'], 0.004)
    m.bz(-0.68, 0.68, -0.42, 0.02, 0, 0.36, d['iron'], 0.01); [m.bz(s * 0.68 - 0.012, s * 0.68 + 0.012, -0.42, 0.02, 0, 1.5, d['iron'], 0.004) for s in (-1, 1)]; P.put(m); t = math.radians(16)
    for i in range(3): P.pic('magazines', (11.2, 4.95 - 0.05 - 0.16 * i - 0.016, 1.35 - 0.36 * i + 0.01), 1.3, 0.29, 0, rx=90 - 16, uv=((0, 0, 1, 1), (0.17, 0, 1, 1), (0, 0, 0.83, 1))[i])
    b = P.B('sweets'); b.at((11.62, 3.2, 0), 90)
    for z in (0.3, 0.6, 0.9): b.bz(-0.7, 0.7, -0.2, 0.2, z - 0.02, z, d['chrome'], 0.003); [b.box((-0.62 + 0.095 * i, s * 0.13, z + 0.045), (0.08, 0.12, 0.09), d[('red', 'yellow', 'blue', 'green', 'mustard', 'teal')[(i * 5 + int(z * 10)) % 6]], 0.006) for i in range(14) for s in (-1, 1)]
    b.bz(-0.72, 0.72, -0.03, 0.03, 0, 1.15, d['whiteP'], 0.006); P.put(b)
    # can pyramid that is begging to fall
    q = Goods(P, 'pyramid'); q.at((5.4, 4.5, 0), 0); r = 0.056
    for lv in range(8):
        n = 8 - lv
        for i in range(n):
            for j in range(max(1, 4 - lv // 2)): q.pack(2, 3 if (i + lv) % 2 else 5, (i - (n - 1) / 2) * 0.115, (j - (max(1, 4 - lv // 2) - 1) / 2) * 0.115 - r, lv * 0.146, 1.1)
    q.done(); P.pic('pricetag', (5.4, 4.1, 0.2), 0.42, 0.25, 0, rx=75, frame=d['yellow']); P.snap('stand', (5.4, 3.6, 0), 180, note='can pyramid')
    # entry: automatic look, mats, carts, baskets, corkboard
    e = P.B('entry'); w_ = 1.25; k = d['whiteP']; [e.bz(a_, c_, -0.03, 0.03, u, v, k, 0.006) for a_, c_, u, v in ((0, 0.12, 0.02, 2.36), (w_ - 0.12, w_, 0.02, 2.36), (0.12, w_ - 0.12, 0.02, 0.3), (0.12, w_ - 0.12, 2.24, 2.36))]; e.quad([(0.12, 0, 0.3), (w_ - 0.12, 0, 0.3), (w_ - 0.12, 0, 2.24), (0.12, 0, 2.24)], d['glassc']); [e.box((w_ / 2, s * 0.05, 1.05), (1.0, 0.03, 0.1), d['green'], 0.01) for s in (-1, 1)]; P.joint(e, (6.875, 1.05, 0), 0, 'rot', 92, 0, name='entry'); P.snap('door', (7.5, 2.0, 0), 0, note='entry inside'); P.snap('door', (7.5, -0.5, 0), 180, note='entry outside')
    b = P.B('mat'); b.box((7.5, 1.9, 0.008), (2.0, 1.2, 0.014), d['dark'], 0.004); P.put(b); P.text('WELCOME, NICE WALLET', (7.5, 1.85, 0.017), 0.125, w, 180, rx=0, extrude=0.001)
    [cart(P, (3.9 + 0.26 * i, 1.3, 0), 90, nest=1) for i in range(6)]; cart(P, (6.9, 8.25, 0), 5, 9, 3); cart(P, (11.55, 1.05, 0), 70, 4, 6)
    b = P.B('baskets'); [basket(b, 8.75, 1.75, 0.03 + 0.055 * i, i == 8, i) for i in range(9)]; bin_(b, 9.25, 1.35, 0, 0.17, 0.62, d['green'], seed=8)
    b.bz(13.7, 14.6, 0.6, 1.0, 0, 0.9, d['whiteP'], 0.02); b.lathe((14.15, 0.8, 0.9), [(0.14, 0), (0.19, 0.03), (0.19, 0.4), (0.14, 0.46)], d['glassc'], 22, caps=False); P.put(b); rk = P.B('claw')                       # gumball / toy machine
    for i in range(60): a, u = rnd.uniform(0, 6.28), rnd.uniform(0, 1) ** 0.5; rk.ball((14.15 + u * 0.14 * math.cos(a), 0.8 + u * 0.14 * math.sin(a), 0.94 + rnd.uniform(0, 0.24)), 0.032, d[('red', 'yellow', 'blue', 'green', 'whiteP')[i % 5]], 9, 6)
    P.put(rk); P.on('corkboard', R, 'E', 2.0, 1.8, 1.15, 0.8, frame=d['woodl']); P.on('banned', R, 'E', 3.35, 1.8, 0.55, 0.73, frame=d['red']); P.on('promo3', R, 'E', 4.6, 2.2, 0.85, 1.19, frame=d['green']); P.on('promo2', R, 'W', 1.7, 2.1, 0.85, 1.19, frame=d['green']); P.on('promo1', R, 'W', 9.3, 2.1, 1.0, 1.4, frame=d['green']); P.on('promo3', R, 'W', 11.4, 2.1, 1.0, 1.4, frame=d['green'])
    P.text('BRICK MART: STACKED WITH SAVINGS', (6.0, YN - 0.03, 3.15), 0.36, g, 0, 'shop:N', extrude=0.02); P.text('STAFF ONLY. YES, BIX, YOU TOO.', (13.2, YN - 0.03, 3.05), 0.13, d['red'], 0, 'shop:N', extrude=0.006)
    for s in (-1, 1): door(P, R, 'N', 13.2 + s * 0.5, 0.995, 2.7, 'swing', hinge=s, name=f'stock_{"ab"[s > 0]}')
    wet_sign(P, (10.5, 9.4, 0), 70); b = P.B('spill'); b.smooth_lathe((10.6, 10.05, 0), [(0.32, 0.0005), (0.24, 0.003), (0.001, 0.004)], d['whiteP'], 24); b.box((6.4, 3.2, 0.004), (0.09, 0.2, 0.003), d['paper'], 0, rz=33); b.box((8.7, 6.2, 0.004), (0.09, 0.24, 0.003), d['paper'], 0, rz=-20); P.put(b); g3 = Goods(P, 'dropped'); g3.at((10.75, 9.95, 0), 0); g3.pack(5, 1, 0, 0, 0, 1.0, 0.4); g3.done()['movable'] = 1; b = P.B('ext'); R.on(b, 'E', 5.55, 0.35); extinguisher(b); P.put(b, 'shop:E'); b = P.B('clock'); R.on(b, 'E', 6.2, 2.6); clock_(b, 0, 0.24, g, 9, 17); P.put(b, 'shop:E')
    b = P.B('ladder'); b.at((3.75, 10.6, 0), 90); [b.bar((s * 0.22, 0.25, 0), (s * 0.17, 0, 1.1), 0.018, d['yellow'], 8) or b.bar((s * 0.22, -0.25, 0), (s * 0.17, 0, 1.1), 0.018, d['yellow'], 8) for s in (-1, 1)]; [b.box((0, 0.2 - 0.06 * i, 0.25 + 0.27 * i), (0.4, 0.13, 0.03), d['greyp'], 0.004) for i in range(3)]; b.box((0, 0, 1.11), (0.4, 0.2, 0.04), d['yellow'], 0.008); P.put(b)['movable'] = 1; b = P.B('restock'); [b.box((4.72, 7.75 + 0.02 * i, 0.16 + 0.32 * i), (0.46, 0.36, 0.31), d['card'], 0.006, rz=8 * i - 6) for i in range(2)]; P.put(b)


def stock(P):
    d = mats(); R = P.room('stk', X0, X1, 14.76, 19.62, 3.4); cw = pbr('i_blockw', 'concrete_wall_006', 0.45, tint=0xc9d0d4, grey=True, dirt=0.2); L = [(0, 1.1, plain('i_stkb', 0x5f8fb0, 0.6, bump=0.15), 0.004), (1.1, 3.4, cw, 0)]; [R.wall(s, L, base=d['dark'], t=0.05) for s in 'WE']; R.wall('S', L, holes=[(12.2, 14.2, 0, 2.7)], base=d['dark'], t=0.07, case=d['steel']); R.wall('N', L, holes=[(10.55, 12.95, 0, 2.7)], base=d['dark'], t=0.07, case=d['iron'], switches=(10.2,)); rnd = random.Random(15)
    a = P.B('sfloor'); a.bz(X0, X1, 14.7, 19.8, -0.05, 0, d['concrete'], 0); [a.bz(10.4, 13.1, 16.6 + 0.0, 16.7, 0, 0.0015, d['yellow'], 0), a.bz(10.4, 10.5, 16.7, 19.6, 0, 0.0015, d['yellow'], 0), a.bz(13.0, 13.1, 16.7, 19.6, 0, 0.0015, d['yellow'], 0)]; P.put(a); c = P.B('sceil'); c.bz(0.3, 14.7, 14.7, 19.7, 3.4, 3.44, w := d['whiteP'], 0); [c.bz(0.32, 14.68, y - 0.05, y + 0.05, 3.25, 3.4, d['steel'], 0.006) for y in (15.8, 17.2, 18.6)]; [tubes(P, c, x, 17.2, 3.24, 1.8, 'x', 105, 0xeef6ff, 0.3) for x in (2.6, 6.2, 9.8, 13.2)]; c.pipe([(0.6, 19.4, 3.1), (14.4, 19.4, 3.1)], 0.045, d['red'], 12); c.pipe([(0.6, 19.25, 3.15), (14.4, 19.25, 3.15)], 0.03, d['steel'], 10); P.put(c, 'stk:C')
    # pallet racking on the back wall, boxes and goods
    b = P.B('racking'); g = Goods(P, 'stockgoods')
    for x0, x1, y in ((0.5, 5.0, 19.55), (5.3, 9.8, 19.55)):
        for x in (x0, (x0 + x1) / 2, x1):
            for yy in (y, y - 0.85): b.box((x, yy, 1.55), (0.08, 0.06, 3.1), d['blue'], 0.004)
            [b.bar((x, y, 0.3 + 0.7 * k), (x, y - 0.85, 0.75 + 0.7 * k), 0.012, d['blue'], 6) for k in range(3)]
        for z in (0.95, 1.95, 2.85):
            for yy in (y, y - 0.85): b.box(((x0 + x1) / 2, yy, z), (x1 - x0, 0.045, 0.1), d['yellow'] if yy < y else d['blue'], 0.004)
            b.box(((x0 + x1) / 2, y - 0.42, z + 0.055), (x1 - x0 - 0.1, 0.8, 0.012), d['woodl'], 0)
        for z, hm in ((0.0, 0.8), (1.012, 0.82), (2.012, 0.72)):
            x = x0 + 0.08
            while x < x1 - 0.5:
                w1, d1, h1 = rnd.uniform(0.4, 0.62), rnd.uniform(0.5, 0.7), rnd.uniform(0.28, 0.42)
                if abs(x + w1 / 2 - (x0 + x1) / 2) < w1 / 2 + 0.05: x = (x0 + x1) / 2 + 0.06
                if x + w1 > x1 - 0.05: break
                if rnd.random() < 0.18 and z > 0.5: g.row((x, y - 0.8, z + 0.001), 0, 0.6, rnd.choice(((2,), (5,), (0,))), rnd, 1.0, 0.33, 0, 3); x += 0.64; continue
                for k in range(int(hm / h1)): b.box((x + w1 / 2, y - 0.44 + rnd.uniform(-0.03, 0.03), z + h1 * (k + 0.5)), (w1 - 0.015, d1, h1 - 0.006), d['card'], 0.006, rz=rnd.uniform(-2, 2)); b.box((x + w1 / 2, y - 0.44, z + h1 * (k + 1) - 0.002), (w1 - 0.02, 0.06, 0.004), d['woodl'], 0); rnd.random() < 0.7 and b.box((x + w1 * 0.3, y - 0.44 - d1 / 2 - 0.032, z + h1 * (k + 0.5)), (0.12, 0.003, 0.08), d[rnd.choice(('paper', 'red', 'green', 'blue'))], 0)
                x += w1 + 0.03
    P.put(b, 'stk:N'); g.done('stk:N')
    # roll-up door that lifts, and its box
    q = P.B('roll'); n = 18; [q.box((0, 0, 0.075 + 0.15 * i), (2.38, 0.03, 0.142), d['steel'], 0.01) for i in range(n)]; q.box((0, 0.019, 1.36), (2.37, 0.01, 2.68), d['iron'], 0); q.box((0, -0.03, 0.05), (2.38, 0.03, 0.1), d['yellow'], 0.006); [q.box((s * 0.6, -0.04, 0.3), (0.16, 0.03, 0.03), d['dark'], 0.006) for s in (-1, 1)]; o = P.joint(q, (11.75, 19.57, 0), 0, 'rot', 0, 0, 'stk:N', name='rollup'); o['joint'] = 'roll'; o['height'] = 2.7; o['lim'] = 2.5; b = P.B('rollbox'); [(b.bz(*sorted((11.75 + s * 1.196, 11.75 + s * 1.29)), 19.45, 19.62, 0, 2.78, d['iron'], 0.004), b.bz(*sorted((11.75 + s * 1.13, 11.75 + s * 1.2)), 19.45, 19.51, 0, 2.78, d['iron'], 0.004)) for s in (-1, 1)]; b.bz(10.45, 13.05, 19.2, 19.53, 2.76, 3.24, d['iron'], 0.02); [b.pipe([(13.1, 19.45, 2.9), (13.1, 19.45, 0.9)], 0.012, d['chrome'], 6)]; P.put(b, 'stk:N'); P.snap('door', (11.75, 18.6, 0), 180, note='loading door')
    # pallets, pallet jack, milk crates, broom, time clock, desk
    b = P.B('pallets')
    for x, y, k in ((7.2, 15.75, 1), (4.6, 15.75, 5)):
        for j in range(k): [b.box((x, y - 0.5 + 0.166 * i, 0.125 + 0.15 * j), (1.2, 0.12, 0.022), d['woodl'], 0.003) for i in range(7)]; [b.box((x + s * 0.52, y + t * 0.45, 0.065 + 0.15 * j), (0.1, 0.12, 0.1), d['woodl'], 0) for s in (-1, 0, 1) for t in (-1, 0, 1)]; [b.box((x + s * 0.52, y, 0.01 + 0.15 * j), (0.1, 1.1, 0.02), d['woodl'], 0) for s in (-1, 0, 1)]
        if k == 1: [b.box((x - 0.38 + 0.38 * i, y - 0.3 + 0.55 * j, 0.137 + 0.3 * l + 0.15), (0.36, 0.5, 0.295), d['card'], 0.006) for l in range(4) for i in range(3) for j in range(2) if not (l == 3 and i == 2)]; b.bz(x - 0.575, x + 0.575, y - 0.56, y + 0.51, 0.3, 0.55, d['glassc'], 0)
    P.put(b); b = P.B('jack'); b.at((9.9, 16.4, 0), 100); [b.box((s * 0.2, -0.45, 0.07), (0.16, 1.15, 0.06), d['red'], 0.02) for s in (-1, 1)]; b.box((0, 0.2, 0.2), (0.56, 0.2, 0.3), d['red'], 0.03); b.cyl((0, 0.32, 0.09), 0.09, 0.14, d['blackrub'], 16, 'x'); b.bar((0, 0.3, 0.3), (0, 0.55, 1.2), 0.022, d['red'], 10); b.pipe([(-0.12, 0.56, 1.22), (-0.13, 0.6, 1.36), (0.13, 0.6, 1.36), (0.12, 0.56, 1.22), (-0.12, 0.56, 1.22)], 0.016, d['dark'], 8); P.put(b)['movable'] = 1
    b = P.B('misc')
    for i in range(3): [crate(b, 1.0 + 0.46 * i, 15.15, 0.3 * j, 0.42, 0.36, 0.28, d['blue'] if (i + j) % 2 else d['red'], (d['whiteP'], None) if j == 2 - i else None, r=0.06) for j in range(3 - i)]
    b.bz(9.0, 11.2, 14.79, 15.4, 0.72, 0.76, d['woodl'], 0.006); [b.box((x, 15.1, 0.36), (0.05, 0.5, 0.72), d['iron'], 0.004) for x in (9.05, 11.15)]; papers(b, 9.5, 15.1, 0.76, 12, rnd); mug(b, 10.1, 15.2, 0.76, d['green'], a=2); b.box((10.6, 15.1, 0.83), (0.34, 0.26, 0.14), d['card'], 0.004); b.cyl((9.85, 15.2, 0.81), 0.035, 0.1, d['dark'], 14); [b.bar((9.85, 15.2, 0.8), (9.85 + 0.03 * math.cos(k), 15.2 + 0.03 * math.sin(k), 0.96), 0.005, d[('red', 'blue', 'yellow')[k]], 6) for k in range(3)]
    b.bar((0.6, 17.6, 0.05), (0.38, 17.75, 1.5), 0.014, d['woodl'], 8); b.box((0.62, 17.58, 0.06), (0.1, 0.4, 0.1), d['blue'], 0.02); bin_(b, 14.25, 18.9, 0, 0.26, 0.8, d['greyp'], seed=9); P.put(b); chair(P, (10.0, 15.85, 0), 180, 'iron', 'leather2'); mop(P, (1.0, 18.1, 0), 60); drinks = P.B('tclock'); R.on(drinks, 'E', 16.6, 1.45); drinks.box((0, -0.07, 0), (0.26, 0.14, 0.34), d['greyp'], 0.015); drinks.box((0, -0.142, 0.09), (0.18, 0.006, 0.08), d['led_g'], 0); [drinks.box((-0.07 + 0.035 * k, -0.012, -0.36 - 0.1 * j), (0.028, 0.02, 0.09), d['paper'], 0) for k in range(5) for j in range(2)]; P.put(drinks, 'stk:E')
    P.on('houserules', R, 'S', 8.4, 1.8, 0.5, 0.7, frame=d['dark']); P.on('calendar', R, 'S', 9.6, 1.75, 0.4, 0.52); P.on('corkboard', R, 'S', 10.6, 1.75, 0.9, 0.63, frame=d['woodl']); P.on('rich', R, 'S', 7.5, 1.8, 0.55, 0.78); P.on('gym_member', R, 'E', 17.6, 1.9, 0.5, 0.7); b = P.B('sext'); R.on(b, 'E', 15.4, 0.35); extinguisher(b); P.put(b, 'stk:E'); P.text('NO NAPS ON THE PALLETS', (4.6, 14.79, 2.6), 0.22, d['red'], 180, 'stk:S', extrude=0.006)
    P.snap('stand', (6.0, 17.5, 0), 0, note='stock middle'); P.snap('put', (10.6, 15.1, 0.76), 0, 0.76)


def build(org): P = Place('mart', org); shop(P); stock(P); return P
