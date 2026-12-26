"""Sharp Cuts: three swivel chairs in front of bulb mirrors, wash corner, waiting bench, till, towel room behind."""
from .props import *

VIEWS = {'front': ((6.9, 2.45, 1.85), (1.6, 8.6, 1.25), 16, 16 / 9), 'chairs': ((3.85, 10.1, 2.0), (1.75, 3.0, 0.95), 16, 16 / 9), 'wait': ((1.0, 4.35, 1.8), (8.3, 5.6, 1.25), 16, 16 / 9), 'duo': ((5.05, 2.1, 1.45), (5.05, 8.0, 1.35), 17, 9 / 16)}
DUO = [('brutus', 'Idle_Talking_Loop', 20, (4.15, 8.6, 0), 8, 'happy', (0, 0)), ('bix', 'Idle_Talking_Loop', 46, (5.95, 7.6, 0), -10, 'smug', (-0.3, 0.2))]
FILL, EXP, GLOW = {'night': 0.55}, {'night': -0.75}, 0.5
X0, X1, Y0, Y1, H = 0.32, 8.68, 0.32, 10.7, 3.8
CH = ((2.05, 2.6, 0), (2.05, 4.9, 0), (2.15, 7.3, 1))                              # chairs: x, y, wide?


def m_():
    d = mats()
    if 'mint' not in d: d.update(mint=plain('i_mint', 0x8fdcc4, 0.35, coat=0.35, bump=0.05), mintl=plain('i_mintl', 0x5cc2a2, 0.36, coat=0.3, bump=0.45, bscale=130), mintd=plain('i_mintd', 0x1f5a4a, 0.4, coat=0.25), black=plain('i_blk', 0x16181b, 0.28, coat=0.5), pearl=plain('i_pearl', 0xf3f5f1, 0.6, bump=0.12, bscale=40), blkl=plain('i_blkl', 0x1b1d21, 0.36, coat=0.3, bump=0.5, bscale=130), hair1=plain('i_hair1', 0x3b2417, 0.8, bump=0.6), hair2=plain('i_hair2', 0xb8772f, 0.8, bump=0.6), blueliq=plain('i_barbi', 0x2a8fe0, 0.06, coat=0.7), marblew=pbr('i_marblew', 'marble_01', 0.5, tint=0xf4f2ec, grey=True, dirt=0, rough=0.4), globe=glow('i_globe', 0xfff4e4, 5, 5, body=(1, 0.98, 0.94)))
    return d


def bchair(P, x, y, wide, open_=0, name='1'):
    """Hydraulic chair: enamel column, chrome arms, tufted leather, head rest, foot rest, pump lever. Its front is -y before the turn; it swivels."""
    d = m_(); w = 1.22 if wide else 0.70; h = 0.47 if wide else 0.57; L = d['leather'] if wide else d['mintl']; c = d['chrome']; r = 0.42 if wide else 0.34; b = P.B('cbase'); b.at((x, y, 0)); b.lathe((0, 0, 0), [(r, 0), (r, 0.03), (r - 0.05, 0.055), (0.13, 0.075), (0.1, 0.1)], c, 36); b.cyl((0, 0, 0.19), 0.085 if not wide else 0.13, 0.2, d['pearl'], 24); b.lathe((0, 0, 0.27), [(0.1, 0), (0.1, 0.03)], c, 24); P.put(b)
    q = P.B('bchair'); q.cyl((0, 0, h - 0.17), 0.055, 0.1, c, 18); q.box((0, 0, h - 0.115), (w - 0.08, 0.5, 0.05), d['black'], 0.015); q.box((0, -0.02, h - 0.045), (w, 0.58, 0.1), L, 0.045); q.push((0, 0.26, h + 0.02), R=rotx(math.radians(-10))); q.box((0, 0.075, 0.33), (w, 0.05, 0.72), d['black'], 0.02); n = 5 if wide else 3
    for i in range(n):
        for j in range(3): q.box((-w / 2 + w * (i + 0.5) / n, 0.022, 0.13 + 0.215 * j), (w / n * 0.985, 0.1, 0.208), L, 0.035)
    for i in range(1, n): [q.ball((-w / 2 + w * i / n, -0.026, 0.237 + 0.215 * j), 0.012, c, 8, 5) for j in range(2)]
    q.box((0, 0.106, 0.33), (w - 0.1, 0.02, 0.6), L, 0.03); [q.box((0, 0.118, z), (w - 0.14, 0.008, 0.012), c, 0.002) for z in (0.13, 0.53)]; q.cyl((0, 0.118, 0.33), 0.07, 0.012, c, 28, 'y'); q.cyl((0, 0.125, 0.33), 0.05, 0.01, d['mintd'], 28, 'y')
    [q.bar((s * 0.09, 0.07, 0.66), (s * 0.09, 0.07, 0.86), 0.011, c, 8) for s in (-1, 1)]; q.box((0, 0.035, 0.86), (0.34, 0.1, 0.17), L, 0.045); q.pop()
    for s in (-1, 1):
        X = s * (w / 2 + 0.05); q.pipe([(X, 0.27, h - 0.1), (X, 0.3, h + 0.12), (X, 0.24, h + 0.2), (X, -0.22, h + 0.2), (X, -0.29, h + 0.12), (X, -0.27, h - 0.1)], 0.018, c, 10); q.box((X, 0.0, h + 0.235), (0.085, 0.42, 0.05), L, 0.022); q.box((X - s * 0.03, 0, h - 0.1), (0.05, 0.5, 0.03), c, 0.006)
        q.bar((s * 0.05, -0.25, h - 0.12), (s * 0.05, -0.55, 0.12), 0.016, c, 10)
    q.box((0, -0.6, 0.11), (0.5 if not wide else 0.8, 0.22, 0.03), c, 0.008, R=rotx(0.12)); [q.box((0, -0.67 + 0.045 * i, 0.119 + 0.0055 * i), (0.44 if not wide else 0.74, 0.014, 0.012), d['black'], 0.003, R=rotx(0.12)) for i in range(4)]; q.bar((w / 2 - 0.04, 0.1, h - 0.14), (w / 2 + 0.2, 0.22, h - 0.2), 0.012, c, 8); q.ball((w / 2 + 0.21, 0.225, h - 0.2), 0.026, d['black'], 10, 7)
    o = P.joint(q, (x, y, 0), -90, 'rot', 180, open_, name=f'chair_{name}'); a = math.radians(-90 + open_); P.snap('sit', (x + 0.02 * math.sin(a), y - 0.02 * math.cos(a), h), -90 + open_, h, 'brutus' if wide else 'both', note='barber chair'); return o


def bulbs(P, b, R, side, c, z, w, h, n=(5, 5)):
    """Mirror with a chrome frame and bulbs all round."""
    d = m_(); R.on(b, side, c, z); b.box((0, -0.02, 0), (w + 0.26, 0.04, h + 0.26), d['black'], 0.012); b.box((0, -0.043, 0), (w + 0.03, 0.012, h + 0.03), d['chrome'], 0.003); b.box((0, -0.052, 0), (w, 0.006, h), d['mirror'], 0); W, K = w + 0.13, h + 0.13
    pts = [(-W / 2 + W * i / (n[0] - 1), s * K / 2) for i in range(n[0]) for s in (-1, 1)] + [(s * W / 2, -K / 2 + K * i / (n[1] - 1)) for i in range(1, n[1] - 1) for s in (-1, 1)]
    for x, zz in pts: b.cyl((x, -0.047, zz), 0.026, 0.016, d['chrome'], 14, 'y'); b.ball((x, -0.08, zz), 0.032, d['globe'], 12, 8)
    b.at(); p, _ = R.at(side, c, z + 0.2, 0.5); t, _ = R.at(side, c, 0.9, 2.2); P.light('AREA', p, 24, 0xfff6ea, 0.9, aim=t)


def station(P, R, y, i, rnd):
    """Work top with drawers, tools and tonics under its mirror."""
    d = m_(); b = P.B('top%d' % i); z = 0.98; R.on(b, 'W', y); b.bz(-0.85, 0.85, -0.42, 0, 0.94, z, d['marblew'], 0.01); b.bz(-0.82, 0.82, -0.385, 0, 0.565, 0.59, d['black'], 0.004); b.bz(-0.82, 0.82, -0.385, 0, 0.925, 0.94, d['black'], 0); b.bz(-0.82, 0.82, -0.02, 0, 0.59, 0.925, d['black'], 0); [b.bz(x - 0.0075, x + 0.0075, -0.385, 0, 0.59, 0.925, d['black'], 0) for x in (-0.8125, -0.267, 0.267, 0.8125)]; b.bz(-0.8, 0.8, -0.36, -0.01, 0.553, 0.565, d['chrome'], 0.002)
    b.lathe((-0.62, -0.2, z), [(0.045, 0), (0.05, 0.006), (0.05, 0.17), (0.046, 0.17), (0.046, 0.012)], d['glassc'], 20, caps=False); b.cyl((-0.62, -0.2, z + 0.062), 0.0445, 0.11, d['blueliq'], 20); b.lathe((-0.62, -0.2, z + 0.17), [(0.053, 0), (0.053, 0.018), (0.02, 0.03)], d['chrome'], 20); [b.box((-0.62 + 0.018 * k, -0.2 + 0.012 * (k % 2), z + 0.13), (0.004, 0.026, 0.2), d[('black', 'red', 'mint')[k % 3]], 0, R=roty(0.08 * k)) for k in (-1, 0, 1)]
    for k, (nm, col, cap) in enumerate((('tonic1', 'teal', 'brass'), ('tonic2', 'red', 'chrome'), ('tonic3', 'mustard', 'black'))):
        X = -0.42 + 0.115 * k; b.smooth_lathe((X, -0.13, z), [(0.001, 0), (0.04, 0.002), (0.045, 0.02), (0.045, 0.12), (0.03, 0.15), (0.013, 0.165), (0.013, 0.2)], d[col], 18); b.cyl((X, -0.13, z + 0.212), 0.017, 0.03, d[cap], 12); p = tf(R.at('W', y, z + 0.072)[0], 90)(X, -0.178, 0); P.pic(nm, p, 0.062, 0.05, 90, 'shop:W', rough=0.6)
    b.push((0.1, -0.2, z), 25); b.box((0, 0, 0.022), (0.055, 0.17, 0.044), d['black'], 0.014); b.box((0, -0.095, 0.022), (0.048, 0.03, 0.02), d['chrome'], 0.003); b.box((0, 0.02, 0.045), (0.02, 0.04, 0.006), d['mint'], 0.002); b.pop(); b.pipe([(0.06, -0.12, z + 0.012), (0.02, -0.05, z + 0.01), (0.16, -0.03, z + 0.01), (0.16, -0.012, z + 0.2)], 0.005, d['black'], 6)
    for s in (-1, 1): b.push((0.31, -0.24, z + 0.006), 10 + 12 * s); b.box((0, 0.05, 0), (0.014, 0.12, 0.005), d['chrome'], 0.001); b.torus((-0.012 * s, -0.045, 0), 0.022, 0.0045, d['red'], 16, 6); b.pop()
    b.push((0.5, -0.17, z)); b.cyl((0, 0, 0.02), 0.03, 0.04, d['woodd'], 14); b.lathe((0, 0, 0.04), [(0.022, 0), (0.036, 0.055), (0.02, 0.075), (0.0001, 0.08)], d['cream'], 16); b.pop(); b.lathe((0.63, -0.2, z), [(0.05, 0), (0.058, 0.05), (0.05, 0.05), (0.045, 0.01)], d['whiteP'], 18, caps=False); b.lathe((0.63, -0.2, z), [(0.05, 0.036), (0.0001, 0.05)], d['flour'], 16, caps=False)
    [b.box((0.68, -0.09, z + 0.025 + 0.044 * k), (0.24, 0.15, 0.04), d[('whiteP', 'mint')[k % 2]], 0.014) for k in range(3)]; P.put(b, 'shop:W')
    for k in (-1, 0, 1):
        q = P.B('drawer'); q.bz(-0.235, 0.235, 0.012, 0.34, 0.03, 0.25, d['dark'], 0.004); q.box((0, -0.004, 0.155), (0.52, 0.02, 0.33), d['mintd'], 0.006); q.bar((-0.09, -0.032, 0.2), (0.09, -0.032, 0.2), 0.008, d['chrome'], 8); [q.box((e * 0.08, -0.02, 0.2), (0.012, 0.03, 0.012), d['chrome'], 0) for e in (-1, 1)]; [q.box((-0.16 + 0.08 * e, 0.12, 0.255), (0.05, 0.16, 0.012), d[('red', 'chrome', 'black', 'whiteP', 'mint')[(e + i) % 5]], 0.004) for e in range(5)]
        P.joint(q, tf(R.at('W', y, 0.603, 0.40)[0], 90)(k * 0.53, 0, 0), 90, 'slide', 0.24, 0.14 if (i, k) == (1, 1) else 0, 'shop:W', name=f'drawer_{i}{k + 1}')
    b = P.B('mir%d' % i); bulbs(P, b, R, 'W', y, 1.98, 1.24 if i < 2 else 1.5, 1.28, (6 if i < 2 else 7, 6)); P.put(b, 'shop:W'); P.snap('put', tf(R.at('W', y, z)[0], 90)(-0.1, -0.33, 0), 90, z, note='work top')


def wash(P, x, y, rz=180):
    """Back-wash unit: reclined chair with a ceramic basin behind the neck. The customer faces -y before the turn."""
    d = m_(); b = P.B('wash'); b.at((x, y, 0), rz); b.box((0, 0.62, 0.42), (0.6, 0.42, 0.84), d['black'], 0.03); b.box((0, 0.62, 0.86), (0.66, 0.56, 0.05), d['whiteP'], 0.02); b.lathe((0, 0.62, 0.9), [(0.2, -0.1), (0.25, 0.0), (0.29, 0.1), (0.31, 0.11), (0.31, 0.13), (0.27, 0.13), (0.22, 0.0), (0.16, -0.03), (0.0001, -0.035)], d['whiteP'], 28, caps=False); b.cyl((0, 0.62, 0.868), 0.025, 0.006, d['chrome'], 12)
    b.cyl((0.0, 0.94, 0.95), 0.028, 0.14, d['chrome'], 14); b.pipe([(0, 0.94, 1.0), (0, 0.94, 1.12), (0, 0.88, 1.17), (0, 0.78, 1.15)], 0.013, d['chrome'], 10); b.cyl((0, 0.765, 1.13), 0.026, 0.05, d['chrome'], 14); b.bz(-0.3, 0.3, 0.86, 1.02, 0, 0.9, d['mintd'], 0.02); [b.cyl((s * 0.1, 0.94, 0.94), 0.018, 0.08, d[m], 12) for s, m in ((-1, 'red'), (1, 'blue'))]
    b.box((0, -0.05, 0.4), (0.62, 0.62, 0.13), d['blkl'], 0.05); b.box((0, -0.05, 0.2), (0.4, 0.46, 0.28), d['chrome'], 0.02); b.push((0, 0.24, 0.42), R=rotx(math.radians(-24))); b.box((0, 0.02, 0.28), (0.6, 0.11, 0.56), d['blkl'], 0.045); b.pop(); [b.pipe([(s * 0.34, 0.2, 0.36), (s * 0.34, 0.2, 0.6), (s * 0.34, -0.3, 0.6), (s * 0.34, -0.3, 0.36)], 0.018, d['chrome'], 10) for s in (-1, 1)]; [b.box((s * 0.34, -0.05, 0.63), (0.08, 0.44, 0.045), d['blkl'], 0.018) for s in (-1, 1)]
    P.put(b); P.snap('sit', tf((x, y, 0), rz)(0, -0.08, 0.465), rz, 0.465, note='wash chair')


def pole(P, x, y, z, rz=0):
    """Glass pole with the turning stripes."""
    d = m_(); b = P.B('pole'); b.at((x, y, z), rz); b.lathe((0, 0, 0), [(0.03, -0.09), (0.1, -0.02), (0.1, 0.04)], d['chrome'], 24); b.lathe((0, 0, 0.74), [(0.1, 0), (0.1, 0.05), (0.06, 0.1), (0.02, 0.13)], d['chrome'], 24); n, st = 24, 30
    for i in range(st):
        z0, z1 = 0.04 + 0.7 * i / st, 0.04 + 0.7 * (i + 1) / st
        for j in range(n): a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n; m = ('globe', 'red', 'globe', 'blue')[int((j / n + i / st * 1.6) * 4) % 4]; b.quad([(0.082 * math.cos(a0), 0.082 * math.sin(a0), z0), (0.082 * math.cos(a1), 0.082 * math.sin(a1), z0), (0.082 * math.cos(a1), 0.082 * math.sin(a1), z1), (0.082 * math.cos(a0), 0.082 * math.sin(a0), z1)], d[m])
    b.lathe((0, 0, 0), [(0.094, 0.04), (0.094, 0.74)], d['glassc'], 28, caps=False); return b


def build(org):
    P = Place('barber', org); d = m_(); rnd = random.Random(11); R = P.room('shop', X0, X1, Y0, Y1, H); tl = pbr('i_mtile', 'long_white_tiles', 0.75, tint=0x9fe6d0, grey=True, dirt=0.05, rough=0.5); up = d['pearl']; L = [(0, 1.22, tl, 0), (1.22, 1.3, d['black'], 0.018), (1.3, 3.1, up, 0), (3.1, 3.16, d['black'], 0.012), (3.16, H, d['mint'], 0)]; k = dict(base=d['black'], crown=d['whiteP'])
    R.wall('W', L, sockets=(3.75, 6.1), **k); R.wall('E', L, sockets=(3.0, 9.7), switches=(2.55,), **k); R.wall('N', L, holes=[(6.95, 8.05, 0, 2.45)], t=0.1, case=d['black'], switches=(6.6,), **k); b = P.B('ribs'); b.bz(X0, X1, 0.3, 0.33, 3.26, H, d['mint'], 0); P.put(b)
    checker(P, 'floor', X0, X1, Y0, Y1 + 0.1, 0.44, plain('i_shopt1', 0xf1f3ee, 0.18, coat=0.5, vary=0.06), plain('i_shopt2', 0x1a1c1f, 0.18, coat=0.5, vary=0.1), d['greyp'])
    c = P.B('ceil'); c.bz(0.3, 8.7, 0.3, 12.7, H, H + 0.04, d['ceil'], 0); s = 0.836                # pressed tin panels
    for i in range(10):
        for j in range(12): x, y = X0 + s * (i + 0.5), Y0 + 0.865 * (j + 0.5); c.box((x, y, H - 0.008), (s - 0.05, 0.82, 0.016), d['whiteP'], 0.006); c.box((x, y, H - 0.02), (s - 0.28, 0.58, 0.014), d['whiteP'], 0.006); c.lathe((x, y, H - 0.027), [(0.12, 0), (0.07, -0.014), (0.0001, -0.02)][::-1], d['whiteP'], 16, caps=False)
    ceiling_bits(c, [(4.3, 4.4), (4.3, 9.0)], H - 0.03); ceiling_bits(c, [(7.6, 7.0)], H - 0.03, 'smoke')
    for x, y in ((3.3, 3.0), (3.3, 5.8), (3.3, 8.6), (6.3, 3.6), (6.3, 6.4), (6.3, 9.2)): c.cyl((x, y, H - 0.045), 0.075, 0.04, d['chrome'], 20); c.bar((x, y, H - 0.05), (x, y, 3.32), 0.011, d['chrome'], 8); c.lathe((x, y, 3.3), [(0.05, 0.04), (0.085, 0.0), (0.085, -0.03)][::-1], d['chrome'], 22, caps=False); c.ball((x, y, 3.1), 0.185, d['globe'], 22, 14); P.light('POINT', (x, y, 2.86), 42, 0xfff3e2, 0.17)
    P.put(c, 'shop:C'); leaf = entry(P, 6.66, d['black'], 'chrome', lim=94); [stick(P.text(t_, (6.66 + x, 1.09, 1.68), 0.1, d['mint'], 180, extrude=0.002), leaf[x > 0]) for t_, x in (('BYE,', 0.55), ('HANDSOME', -0.55))]
    door(P, R, 'N', 7.5, 1.1, 2.45, 'panel', d['mintd'], name='towels', hinge=1, lim=80); P.text('TOWELS. NOT YOU, BIX.', (7.5, 10.68, 2.68), 0.125, d['black'], 0, 'shop:N', extrude=0.004)
    # stations along the W wall
    for i, (x, y, wd) in enumerate(CH): station(P, R, y, i, rnd); bchair(P, x, y, wd, (0, 58, 0)[i], str(i + 1)); m = P.B('mat'); m.lathe((x, y, 0), [(0.92, 0), (0.92, 0.008), (0.88, 0.012), (0.0001, 0.012)] if not wd else [(1.0, 0), (1.0, 0.008), (0.96, 0.012), (0.0001, 0.012)], d['blackrub'], 48, caps=False); P.put(m); P.snap('stand', (x + 1.15, y + 0.25, 0), -90, note='behind the chair')
    P.text('RESERVED: BRUTUS', (0.36, 7.3, 2.93), 0.1, d['red'], 90, 'shop:W', extrude=0.006)
    b = P.B('floormess')                                                         # cut hair, a broom with its pile, a dustpan
    for _ in range(170): a, q = rnd.uniform(0, 6.28), rnd.gauss(0.72, 0.22); j = rnd.randrange(3); b.box((CH[j][0] + q * math.cos(a), CH[j][1] + q * math.sin(a), 0.0145), (rnd.uniform(0.02, 0.07), 0.007, 0.004), d[rnd.choice(('hair1', 'hair2', 'black'))], 0, rz=rnd.uniform(0, 180))
    for _ in range(130): a, q = rnd.uniform(0, 6.28), abs(rnd.gauss(0, 0.11)); b.box((4.1 + q * math.cos(a), 5.95 + q * math.sin(a), 0.004 + max(0, 0.05 - 0.3 * q)), (rnd.uniform(0.03, 0.08), 0.01, 0.007), d[rnd.choice(('hair1', 'hair2', 'hair1'))], 0, R=rotz(rnd.uniform(0, 3)) @ roty(rnd.uniform(-0.4, 0.4)))
    P.put(b); b = P.B('broom'); b.box((0, 0, 0.055), (0.34, 0.05, 0.05), d['red'], 0.01); [b.box((-0.15 + 0.02 * i, 0, 0.018), (0.013, 0.045, 0.036), d['cream'], 0) for i in range(16)]; b.bar((0, 0, 0.07), (0, 0.32, 1.36), 0.013, d['woodl'], 10); P.put(b, None, (6.35, 10.32, 0), 0)['movable'] = 1; P.snap('grab', (6.35, 10.2, 1.0), 0, 1.0, note='broom')
    # wash corner on the N wall
    z = P.B('washback'); z.bz(0.4, 4.2, Y1 - 0.02, Y1, 1.3, 2.0, tl, 0); z.bz(0.42, 4.18, Y1 - 0.24, Y1, 2.02, 2.06, d['marblew'], 0.008); [z.box((x, Y1 - 0.12, 1.96), (0.03, 0.2, 0.09), d['chrome'], 0.004) for x in (0.7, 2.3, 3.9)]; z.bz(X0, 4.25, 9.62, 9.66, 0, 0.012, d['chrome'], 0)
    for i in range(16):
        x = 0.56 + 0.232 * i; m = ('teal', 'mint', 'whiteP', 'red', 'mustard')[i % 5]; ZZ = 2.06
        if i % 4 == 3: [z.box((x, Y1 - 0.13, ZZ + 0.03 + 0.055 * j), (0.21, 0.17, 0.05), d[('whiteP', 'mint')[j % 2]], 0.018) for j in range(4)]
        else: z.cyl((x, Y1 - 0.12, ZZ + 0.1), 0.045, 0.2, d[m], 16); z.cyl((x, Y1 - 0.12, ZZ + 0.225), 0.018, 0.05, d['black'], 10); z.lathe((x, Y1 - 0.12, ZZ), [(0.0462, 0.05), (0.0462, 0.13)], d['paper'], 16, caps=False)
    P.put(z, 'shop:N'); [wash(P, x, 9.58, 0) for x in (1.15, 2.65)]; P.snap('stand', (1.9, 8.55, 0), 180, note='wash corner')
    b = P.B('steamer'); b.at((4.05, 10.68, 0)); b.box((0, -0.22, 0.45), (0.5, 0.42, 0.9), d['black'], 0.015); b.box((0, -0.22, 1.1), (0.46, 0.38, 0.38), d['steel'], 0.02); b.box((0, -0.42, 1.1), (0.36, 0.012, 0.26), d['water'], 0.004); b.bar((0.2, -0.45, 1.0), (0.2, -0.45, 1.2), 0.01, d['chrome'], 8); b.box((-0.17, -0.42, 1.26), (0.03, 0.01, 0.02), d['led_r'], 0); [b.box((-0.12 + 0.12 * i, -0.22, 1.33 + 0.03), (0.11, 0.3, 0.06), d['whiteP'], 0.025) for i in range(3)]; P.put(b, 'shop:N'); P.text('HOT TOWELS', (4.05, 10.245, 0.72), 0.062, d['mint'], 0, 'shop:N', extrude=0.002)
    # E side: bench, poster wall, hooks; till towards the back
    for i, y in enumerate((3.75, 4.75, 5.75)):
        b = P.B('waitseat'); b.at((X1 - 0.02, y, 0), -90); b.box((0, -0.31, 0.44), (0.92, 0.54, 0.11), d['mintl'], 0.04); b.push((0, -0.07, 0.5), R=rotx(math.radians(-7))); [b.box((-0.23 + 0.46 * j, 0.0, 0.25), (0.455, 0.09, 0.44), d['mintl'], 0.035) for j in (0, 1)]; b.pop(); b.box((0, -0.3, 0.37), (0.94, 0.46, 0.03), d['chrome'], 0.006); [(b.bar((s * 0.42, -0.5, 0), (s * 0.42, -0.5, 0.37), 0.017, d['chrome'], 10), b.bar((s * 0.42, -0.1, 0), (s * 0.42, -0.1, 0.37), 0.017, d['chrome'], 10)) for s in (-1, 1)]; P.put(b); P.snap('sit', (X1 - 0.35, y, 0.495), -90, 0.495, note='waiting bench')
    b = P.B('mags'); b.box((8.28, 6.72, 0.24), (0.62, 0.6, 0.48), d['black'], 0.02); b.box((8.28, 6.72, 0.49), (0.66, 0.64, 0.03), d['marblew'], 0.01); papers(b, 8.2, 6.6, 0.505, 3, rnd, m=d['red']); papers(b, 8.36, 6.86, 0.505, 2, rnd, m=d['teal']); mug(b, 8.12, 6.92, 0.506, d['mint'], a=1); P.put(b)['movable'] = 0; P.pic('magazines', (8.2, 6.6, 0.5215), 0.2, 0.28, 12, rx=0); P.on('bar_styles', R, 'E', 4.35, 2.18, 1.05, 1.34, frame=d['black']); P.on('bar_retro', R, 'E', 5.72, 2.2, 0.82, 1.16, frame=d['chrome']); P.on('bar_before', R, 'E', 6.95, 2.1, 0.9, 0.6, frame=d['black'])
    b = P.B('hooks'); R.on(b, 'E', 2.75, 1.95); b.box((0, -0.015, 0), (0.7, 0.03, 0.11), d['woodd'], 0.008); [b.pipe([(x, -0.03, 0.0), (x, -0.08, -0.01), (x, -0.1, 0.03)], 0.008, d['chrome'], 8) for x in (-0.25, 0, 0.25)]
    for x, m, w_, l_ in ((-0.25, 'teal', 0.34, 0.8), (0.25, 'mustard', 0.3, 0.66)): b.grid([[(x + (u - 0.5) * w_ * (0.55 + 0.45 * v), -0.075 - 0.035 * math.sin(u * 14) * v, 0.0 - l_ * v) for u in np.linspace(0, 1, 19)] for v in np.linspace(0, 1, 9)], d[m])
    P.put(b, 'shop:E')
    b = P.B('till'); b.at((-0.25, 0, 0)); b.bz(7.35, 7.95, 7.55, 9.55, 0.08, 1.02, d['mintd'], 0.012); b.bz(7.4, 7.9, 7.6, 9.5, 0, 0.08, d['dark'], 0); b.bz(7.27, 8.03, 7.45, 9.65, 1.02, 1.08, d['marblew'], 0.012); [b.box((7.338, 7.79 + 0.38 * i, 0.55), (0.025, 0.33, 0.74), d['mint'], 0.008) for i in range(5)]; b.bz(7.31, 7.34, 7.56, 9.54, 0.08, 0.14, d['chrome'], 0.003); z = 1.08; b.lathe((7.62, 9.38, z), [(0.08, 0), (0.1, 0.02), (0.1, 0.2), (0.075, 0.23)], d['glassc'], 20, caps=False); [b.ball((7.62 + 0.05 * math.cos(q * 2.4), 9.38 + 0.05 * math.sin(q * 2.4), z + 0.03 + 0.012 * q), 0.026, d[('red', 'yellow', 'mint', 'blue')[q % 4]], 10, 6) for q in range(14)]; b.lathe((7.55, 7.72, z), [(0.05, 0), (0.05, 0.13), (0.043, 0.13), (0.043, 0.01)], d['black'], 16, caps=False); [b.bar((7.55, 7.72, z + 0.02), (7.55 + 0.05 * math.cos(q), 7.72 + 0.05 * math.sin(q), z + 0.25), 0.006, d[('chrome', 'red', 'black')[q % 3]], 6) for q in range(5)]; papers(b, 7.62, 9.05, z, 6, rnd); P.put(b); register(P, (7.67, 8.45, z), -90); P.snap('stand', (8.27, 8.5, 0), -90, note='behind till'); P.snap('stand', (6.1, 8.8, 0), 90, note='pay'); P.snap('put', (7.2, 8.0, z), -90, z); stepstool(P, (6.68, 7.95, 0), 90)
    [P.on(*q, frame=d[f], rough=0.4) for *q, f in (('bar_price', R, 'E', 8.45, 2.25, 1.25, 1.0, 'chrome'), ('bar_champ', R, 'E', 9.75, 2.35, 0.72, 0.535, 'black'), ('bar_license', R, 'E', 9.75, 1.68, 0.56, 0.4, 'brass'), ('bar_retro', R, 'N', 5.35, 2.15, 0.78, 1.1, 'black'))]
    b = P.B('clock'); R.on(b, 'N', 2.9, 2.86); clock_(b, 0, 0.24, d['chrome'], 4, 47); P.put(b, 'shop:N'); b = P.B('radio'); b.push((5.35, 10.5, 0)); b.box((0, 0, 0.42), (0.8, 0.36, 0.84), d['woodd'], 0.02); b.box((0, 0, 1.0), (0.44, 0.2, 0.3), d['mint'], 0.05); b.cyl((-0.1, -0.103, 1.0), 0.09, 0.012, d['black'], 24, 'y'); b.box((0.12, -0.102, 1.05), (0.13, 0.008, 0.05), d['led_y'], 0.002); [b.cyl((0.08 + 0.08 * i, -0.108, 0.95), 0.02, 0.02, d['chrome'], 14, 'y') for i in (0, 1)]; b.bar((0.18, 0.05, 1.14), (0.34, 0.05, 1.5), 0.004, d['chrome'], 6); b.pop(); P.put(b, 'shop:N')
    P.put(pole(P, 0.62, 1.05, 1.5, 0)); b = P.B('polearm'); b.bar((0.34, 1.05, 1.42), (0.62, 1.05, 1.42), 0.016, d['chrome'], 10); b.cyl((0.335, 1.05, 1.42), 0.05, 0.02, d['chrome'], 16, 'x'); P.put(b, 'shop:W')
    b = P.B('trolley'); [b.box((0, 0, z), (0.44, 0.34, 0.018), d['black'], 0.004) for z in (0.16, 0.46, 0.8)]; [b.bar((x, y, 0.07), (x, y, 0.95), 0.011, d['chrome'], 8) for x in (-0.21, 0.21) for y in (-0.16, 0.16)]; [b.cyl((x, y, 0.035), 0.035, 0.022, d['blackrub'], 14, 'x') for x in (-0.21, 0.21) for y in (-0.16, 0.16)]; [b.box((0, y, z + 0.05), (0.42, 0.008, 0.012), d['chrome'], 0) for y in (-0.16, 0.16) for z in (0.16, 0.46, 0.8)]
    [b.cyl((-0.14 + 0.09 * i, 0.09, 0.81 + h / 2), 0.032, h, d[m], 14) for i, (m, h) in enumerate((('teal', 0.17), ('red', 0.2), ('whiteP', 0.15), ('mustard', 0.18)))]; [b.box((-0.13 + 0.06 * i, -0.07, 0.813), (0.018, 0.15, 0.007), d[('chrome', 'black', 'red', 'chrome', 'black')[i]], 0.001) for i in range(5)]; [b.box((-0.1 + 0.2 * i, 0, 0.49 + 0.05 * j), (0.18, 0.28, 0.045), d[('whiteP', 'mint')[(i + j) % 2]], 0.015) for i in (0, 1) for j in range(3)]; [b.cyl((-0.14 + 0.07 * i, 0.0, 0.2), 0.03, 0.055, d[('red', 'blue', 'mint', 'yellow', 'black')[i]], 14, 'y') for i in range(5)]; P.put(b, None, (3.35, 3.7, 0), 70)['movable'] = 1
    b = P.B('gumball'); b.at((5.95, 10.42, 0)); b.lathe((0, 0, 0), [(0.17, 0), (0.17, 0.03), (0.04, 0.06), (0.035, 0.62), (0.13, 0.68)], d['red'], 24, caps=False); b.box((0, 0, 0.79), (0.26, 0.26, 0.24), d['red'], 0.03); b.cyl((0, -0.135, 0.8), 0.045, 0.02, d['chrome'], 18, 'y'); b.box((0, -0.15, 0.8), (0.07, 0.02, 0.014), d['chrome'], 0.003); b.box((0, -0.135, 0.71), (0.08, 0.02, 0.05), d['chrome'], 0.004); b.lathe((0, 0, 0.9), [(0.1, 0.0), (0.17, 0.08), (0.19, 0.17), (0.16, 0.27), (0.09, 0.32)], d['glassc'], 26, caps=False); b.lathe((0, 0, 1.21), [(0.1, 0), (0.09, 0.05), (0.02, 0.07)], d['red'], 22)
    for _ in range(90): z = rnd.uniform(0.02, 0.2); q = (0.075 + 0.075 * min(1, z / 0.1)) * rnd.uniform(0.3, 1); a = rnd.uniform(0, 6.28); b.ball((q * math.cos(a), q * math.sin(a), 0.905 + z), 0.022, d[rnd.choice(('red', 'yellow', 'mint', 'blue', 'whiteP', 'green'))], 8, 6)
    P.put(b); b = P.B('trophies'); R.on(b, 'E', 7.7, 2.86); b.bz(-0.42, 0.42, -0.2, 0, -0.025, 0, d['woodd'], 0.005)
    for i, x in enumerate((-0.27, 0.0, 0.27)): k_ = (0.8, 1.05, 0.8)[i]; b.box((x, -0.1, 0.03), (0.1, 0.1, 0.06), d['black'], 0.006); b.lathe((x, -0.1, 0.06), [(0.03 * k_, 0), (0.012, 0.03), (0.012, 0.07 * k_), (0.05 * k_, 0.1 * k_), (0.065 * k_, 0.22 * k_), (0.06 * k_, 0.22 * k_), (0.0001, 0.12 * k_)], d['brass'], 22, caps=False); [b.torus((x + s_ * 0.07 * k_, -0.1, 0.06 + 0.16 * k_), 0.028, 0.006, d['brass'], 14, 6) for s_ in (-1, 1)]
    P.put(b, 'shop:E'); b = P.B('tvarm'); b.box((8.5, 1.55, 2.93), (0.3, 0.06, 0.06), d['black'], 0.01); b.box((8.33, 1.55, 2.93), (0.07, 1.02, 0.6), d['black'], 0.015); P.put(b, 'shop:E'); P.pic('tv_match', (8.292, 1.55, 2.93), 0.96, 0.54, -90, 'shop:E', glow_=1.4)
    b = P.B('fan'); b.at((4.55, 5.0, 0)); b.lathe((0, 0, H - 0.09), [(0.03, 0), (0.09, 0.05), (0.09, 0.08)], d['chrome'], 20); b.bar((0, 0, H - 0.05), (0, 0, 3.42), 0.014, d['chrome'], 10); b.lathe((0, 0, 3.26), [(0.02, 0), (0.12, 0.03), (0.14, 0.08), (0.12, 0.15), (0.03, 0.18)], d['black'], 26); [(b.push((0, 0, 3.34), 22 + 72 * i), b.box((0.45, 0, 0), (0.66, 0.15, 0.012), d['woodd'], 0.004, R=rotx(0.16)), b.box((0.15, 0, 0), (0.14, 0.05, 0.016), d['chrome'], 0.003), b.pop()) for i in range(5)]; P.put(b, 'shop:C')
    # window display and plants
    b = P.B('window'); b.bz(0.75, 4.9, 0.42, 0.95, 0.52, 0.56, d['marblew'], 0.008); [b.box((x, 0.68, 0.26), (0.05, 0.46, 0.52), d['black'], 0.006) for x in (0.85, 2.8, 4.8)]
    for i, x in enumerate((1.3, 2.1, 2.9)):                                      # wig heads
        b.lathe((x, 0.68, 0.56), [(0.1, 0), (0.1, 0.02), (0.045, 0.05), (0.045, 0.14)], d['chrome'], 18); b.box((x, 0.68, 0.85), (0.25, 0.25, 0.28), d['cream'], 0.03); hm = d[('hair1', 'hair2', 'red')[i]]
        if i == 0: b.box((x, 0.69, 1.05), (0.28, 0.28, 0.15), hm, 0.02); b.box((x, 0.8, 0.94), (0.28, 0.06, 0.14), hm, 0.02)
        elif i == 1: [b.ball((x + 0.1 * math.cos(q * 1.05), 0.69 + 0.1 * math.sin(q * 1.05), 1.0), 0.085, hm, 12, 8) for q in range(6)]; b.ball((x, 0.69, 1.07), 0.1, hm, 12, 8)
        else: [b.box((x, 0.6 + 0.05 * q, 1.03 + 0.05 * math.sin(q * 0.8)), (0.03, 0.045, 0.2), hm, 0.006) for q in range(5)]
    [(b.smooth_lathe((x, 0.66, 0.56), [(0.001, 0), (0.06, 0.003), (0.07, 0.03), (0.07, 0.2), (0.04, 0.25), (0.02, 0.27), (0.02, 0.34)], d[m], 20), b.cyl((x, 0.66, 0.92), 0.026, 0.05, d['brass'], 14)) for x, m in ((3.6, 'teal'), (3.85, 'red'), (4.1, 'mustard'))]; pot(b, 4.62, 0.68, 0.56, 0.9, 'snake', 3, d['mint']); pot(b, 8.35, 0.75, 0, 1.5, 'palm', 6, d['black']); P.put(b)
    b = P.B('bits'); bin_(b, 8.42, 10.38, 0, 0.17, 0.55, d['chrome'], seed=4); P.put(b); b = P.B('rug'); b.bz(5.65, 7.7, 1.25, 2.15, 0, 0.012, d['mintd'], 0.004); P.put(b); P.text('WIPE. SIT. SNIP.', (6.67, 1.7, 0.014), 0.17, d['mint'], 180, rx=0, extrude=0.001)
    # towel room
    T = P.room('store', X0, X1, 10.82, 12.62, 2.9); w = d['cream']; T.wall('W', [(0, 2.9, w, 0)]); T.wall('E', [(0, 2.9, w, 0)]); T.wall('N', [(0, 2.9, w, 0)]); T.wall('S', [(0, 2.9, w, 0)], holes=[(6.95, 8.05, 0, 2.45)], t=0.01); b = P.B('store'); b.bz(X0, X1, 10.8, 12.62, -0.05, 0, d['concrete'], 0); b.bz(0.3, 8.7, 10.8, 12.7, 2.9, 2.94, d['ceil'], 0); tubes(P, b, 6.2, 11.7, 2.9, 1.2, 'x', 30)
    for x in (1.2, 2.7, 4.2, 5.7):
        for j, zz in enumerate(wire_rack(b, x, 12.58, 1.35, 0.42, 2.2, 5)):
            for i in range(5):
                if (i + j) % 4 == 3: b.cyl((x - 0.52 + 0.26 * i, 12.37, zz + 0.13), 0.075, 0.24, d[('teal', 'red', 'mint')[i % 3]], 14); continue
                [b.box((x - 0.52 + 0.26 * i, 12.37, zz + 0.035 + 0.055 * q), (0.24, 0.34, 0.05), d[('whiteP', 'mint', 'black')[(i + j) % 3]], 0.018) for q in range(3 + (i * j) % 3)]
    [b.box((8.2, 12.2, 0.2 + 0.37 * i), (0.6, 0.5, 0.36), d['card'], 0.006) for i in range(4)]; P.put(b); mop(P, (7.0, 12.2, 0)); return P
