"""Street furniture of Brickville. Repeated pieces are built once and instanced; every lamp carries its own light."""
import math, random
from .kit import *
from . import nature as NA

SRC = {}


def once(key, fn):
    if key not in SRC:
        b = Batch(key); fn(b); SRC[key] = b.done(link=False)
    return SRC[key]


def mt():
    return dict(green=plain('f_green', 0x1f4b3f, 0.35, coat=0.4, bump=0.05), dark=plain('f_dark', 0x23272b, 0.4, metal=0.3), steel=plain('f_steel', 0xb6bdc3, 0.3, metal=0.9), wood=pbr('f_wood', 'kitchen_wood', 1.0, tint=(1.15, 0.75, 0.45), dirt=0.15),
                white=plain('c_white', 0xf4f1ea, 0.6), red=plain('f_red', 0xd22c2c, 0.35, coat=0.4), blue=plain('f_blue', 0x1f5fae, 0.35, coat=0.4), yellow=plain('f_yellow', 0xf5b81c, 0.4, coat=0.3), stone=pbr('f_stone', 'granite_tile', 0.5, tint=0xd9d2c4, grey=True, dirt=0.3),
                bulb=glow('f_bulb', 0xffc67a, 14, 0.15, body=(1, 0.96, 0.88)), conc=pbr('f_conc', 'brushed_concrete', 0.6, tint=0xc9c2b5, grey=True, dirt=0.3), black=plain('c_black', 0x141414, 0.5), copper=plain('c_copper', 0x5aa08c, 0.55, metal=0.2, bump=0.2, bscale=8, vary=0.2))


def lamp_avenue(loc, rz):
    """5.6 m lamp post with a lantern hanging over the kerb and a hanging flower basket."""
    m = mt()

    def f(b):
        b.lathe((0, 0, 0), [(0.24, 0), (0.24, 0.12), (0.17, 0.2), (0.15, 0.75), (0.19, 0.8), (0.1, 0.95), (0.075, 3.0), (0.06, 5.3)], m['green'], 14); b.ball((0, 0, 5.42), 0.1, m['green'], 10, 6)
        P = [(0, 0, 4.9)] + [(0, -1.3 + 1.3 * math.cos(a), 4.9 + 0.62 * math.sin(a)) for a in [math.pi * k / 10 for k in range(1, 9)]]; b.pipe(P, 0.035, m['green'], 8); y, z = P[-1][1], P[-1][2]
        b.bar((0, y, z), (0, y, z - 0.12), 0.03, m['green'], 8); b.lathe((0, y, z - 0.45), [(0.3, 0), (0.24, 0.12), (0.06, 0.3), (0.05, 0.35)], m['green'], 18); b.smooth_lathe((0, y, z - 0.44), [(0.001, -0.26), (0.13, -0.22), (0.2, -0.1), (0.21, 0)], m['bulb'], 16)
        b.bar((0, 0, 3.1), (0, 0.62, 3.1), 0.02, m['green'], 6); b.lathe((0, 0.5, 2.62), [(0.1, 0), (0.24, 0.2)], m['wood'], 12); [b.bar((0.0, 0.5, 3.1), (0.2 * math.cos(a), 0.5 + 0.2 * math.sin(a), 2.82), 0.005, m['dark'], 4) for a in (0, 2.1, 4.2)]
        rng = np.random.default_rng(5); NA.leaves(b, [((0, 0.5, 2.86), 0.32, 0.6)], 420, 0.1, NA.leaf_mat('lf_round', 0x2f7d32, 0x8bc34a), rng); fm = plain('c_flw_pink', 0xff8fd0, 0.55)
        for _ in range(26): d = rng.normal(size=3); d /= np.linalg.norm(d); b.ball((d[0] * 0.33, 0.5 + d[1] * 0.33, 2.86 + d[2] * 0.2), 0.04, fm, 6, 4)
    o = inst(once('lamp_avenue', f), loc, rz, 1, 'street'); a = math.radians(rz); y = -1.3 - 1.3 * 0.809; dx, dy = -y * math.sin(a), y * math.cos(a)
    lamp('SPOT', 'streetlamp', (loc[0] + dx, loc[1] + dy, loc[2] + 4.6), 620, 0xffc27c, 0.22, 150); lamp('POINT', 'streetglow', (loc[0] + dx, loc[1] + dy, loc[2] + 4.55), 60, 0xffc27c, 0.25); return o


def lamp_plaza(loc, rz=0):
    m = mt()

    def f(b):
        b.lathe((0, 0, 0), [(0.22, 0), (0.22, 0.1), (0.14, 0.2), (0.12, 0.6), (0.15, 0.66), (0.07, 0.8), (0.05, 3.0)], m['dark'], 14); b.pipe([(-0.42, 0, 3.12), (-0.3, 0, 2.95), (0, 0, 2.9), (0.3, 0, 2.95), (0.42, 0, 3.12)], 0.028, m['dark'], 8)
        for x, z in ((-0.42, 3.16), (0.42, 3.16), (0, 3.36)): b.lathe((x, 0, z - 0.05), [(0.05, 0), (0.09, 0.06)], m['dark'], 12); b.ball((x, 0, z + 0.17), 0.17, m['bulb'], 16, 10)
        b.bar((0, 0, 2.9), (0, 0, 3.32), 0.035, m['dark'], 8)
    lamp('POINT', 'plazalamp', (loc[0], loc[1], loc[2] + 3.45), 230, 0xffc98a, 0.35); return inst(once('lamp_plaza', f), loc, rz, 1, 'street')


def traffic(loc, rz, state='g', name=None):
    """Signal mast with an arm over the lane, side head, walk signal, push button and street name plate. Lens state r/y/g."""
    m = mt(); L = dict(r=glow('sig_r', 0xff2a1a, 9, 3.5), y=glow('sig_y', 0xffb300, 9, 3.5), g=glow('sig_g', 0x1dff7a, 9, 3.5)); off = plain('sig_off', 0x201a18, 0.3); w = glow('sig_walk', 0xffffff, 6, 2)

    def head(b, x, y, z):
        b.box((x, y, z), (0.34, 0.24, 1.0), m['yellow'], 0.03); b.box((x, y + 0.02, z), (0.52, 0.03, 1.18), m['black'], 0.01)
        for k, c in enumerate('ryg'): zz = z + 0.31 - 0.31 * k; b.cyl((x, y - 0.13, zz), 0.115, 0.03, L[c] if c == state else off, 16, 'y'); b.lathe((x, y - 0.12, zz), [(0.13, 0), (0.13, 0.17)], m['black'], 14, caps=False, R=rotx(math.pi / 2), a0=0, a1=math.pi)

    def f(b):
        b.lathe((0, 0, 0), [(0.2, 0), (0.2, 0.15), (0.12, 0.25), (0.09, 5.6)], m['dark'], 12); b.bar((0, 0, 5.3), (-4.6, 0, 5.65), 0.07, m['dark'], 10, r2=0.045); head(b, -4.1, -0.1, 5.15); head(b, -2.4, -0.1, 5.05); head(b, 0, -0.24, 3.2)
        b.box((0.0, 0.0, 2.35), (0.3, 0.3, 0.34), m['dark'], 0.03); b.box((0, -0.16, 2.35), (0.22, 0.02, 0.24), w if state == 'r' else L['r'], 0.01); b.box((0, -0.12, 1.15), (0.12, 0.1, 0.22), m['yellow'], 0.02); b.cyl((0, -0.18, 1.15), 0.03, 0.03, m['steel'], 10, 'y')
    o = inst(once('traffic_' + state, f), loc, rz, 1, 'street')
    if name:
        gp = plain('f_street', 0x12704a, 0.4); b = Batch('streetname'); b.box((-1.1, -0.02, 4.55 + 0.45), (1.5, 0.04, 0.3), gp, 0.02); q = b.done(loc, rz, coll='street'); a = math.radians(rz); t = text(name, (loc[0] - 1.1 * math.cos(a) + 0.05 * math.sin(a), loc[1] - 1.1 * math.sin(a) - 0.05 * math.cos(a), loc[2] + 5.0), 0.17, m['white'], rz, 0.004, c='street')
    return o


def bench(loc, rz):
    m = mt()

    def f(b):
        for i in range(5): b.box((0, -0.2 + 0.1 * i, 0.46), (1.8, 0.08, 0.04), m['wood'], 0.01)
        for i in range(4): b.box((0, 0.27 + 0.035 * i, 0.6 + 0.11 * i), (1.8, 0.035, 0.09), m['wood'], 0.01, R=rotx(-0.3))
        for x in (-0.8, 0, 0.8): b.box((x, 0.0, 0.42), (0.06, 0.52, 0.05), m['green'], 0.01); b.bar((x, -0.2, 0.42), (x, -0.24, 0), 0.025, m['green'], 8); b.bar((x, 0.2, 0.42), (x, 0.26, 0), 0.025, m['green'], 8); b.bar((x, 0.23, 0.44), (x, 0.42, 1.02), 0.022, m['green'], 8)
        for x in (-0.86, 0.86): b.pipe([(x, -0.22, 0.44), (x, -0.24, 0.68), (x, 0.05, 0.72), (x, 0.3, 0.68)], 0.02, m['green'], 8)
    return inst(once('bench', f), loc, rz, (1, 1, 0.82), 'street')


def bin_(loc, rz=0, lid='green'):
    m = mt()

    def f(b):
        b.lathe((0, 0, 0), [(0.22, 0), (0.22, 0.05), (0.27, 0.85), (0.29, 0.88), (0.29, 0.93)], m['dark'], 20)
        for i in range(22): a = 2 * math.pi * i / 22; b.bar((0.245 * math.cos(a), 0.245 * math.sin(a), 0.06), (0.29 * math.cos(a), 0.29 * math.sin(a), 0.84), 0.012, m[lid], 5)
        b.lathe((0, 0, 0.93), [(0.3, 0), (0.28, 0.07), (0.12, 0.1)], m[lid], 20); b.ball((0.08, 0.02, 1.0), 0.08, m['white'], 7, 4); b.cyl((-0.08, -0.05, 1.04), 0.035, 0.12, m['red'], 8)
    return inst(once('bin' + lid, f), loc, rz, 1, 'street')


def mailbox(loc, rz):
    m = mt()

    def f(b):
        b.box((0, 0, 0.72), (0.52, 0.5, 0.95), m['blue'], 0.03); b.lathe((0, 0, 1.19), [(0.26, -0.25), (0.26, 0.25)], m['blue'], 16, R=roty(math.pi / 2) @ rotz(0), a0=0, a1=2 * math.pi); [b.box((sx * 0.2, sy * 0.19, 0.12), (0.07, 0.07, 0.25), m['blue'], 0.01) for sx in (-1, 1) for sy in (-1, 1)]
        b.box((0, -0.25, 1.15), (0.4, 0.05, 0.12), m['steel'], 0.02); b.box((0, -0.255, 0.8), (0.3, 0.01, 0.2), m['white'], 0)
    return inst(once('mailbox', f), loc, rz, 1, 'street')


def newsbox(loc, rz, col='red'):
    m = mt()

    def f(b): b.box((0, 0, 0.72), (0.46, 0.42, 0.66), m[col], 0.03); b.box((0, 0.02, 1.12), (0.46, 0.36, 0.18), m[col], 0.03); b.box((0, 0, 0.2), (0.12, 0.12, 0.4), m['dark']); b.box((0, 0, 0.03), (0.4, 0.4, 0.05), m['dark']); b.box((0, -0.215, 0.78), (0.36, 0.01, 0.38), m['white'], 0); [b.box((0, -0.222, 0.9 - 0.06 * i), (0.3, 0.004, 0.025), m['black'], 0) for i in range(5)]
    return inst(once('news' + col, f), loc, rz, 1, 'street')


def meter(loc, rz):
    m = mt()

    def f(b): b.bar((0, 0, 0), (0, 0, 1.1), 0.035, m['steel'], 10); b.box((0, 0, 1.24), (0.17, 0.12, 0.3), m['dark'], 0.03); b.ball((0, 0, 1.4), 0.085, m['dark'], 12, 7); b.box((0, -0.062, 1.33), (0.11, 0.01, 0.07), glow('meterlcd', 0x9dffb0, 2, 0.6), 0)
    return inst(once('meter', f), loc, rz, 1, 'street')


def bollard(loc):
    m = mt()
    return inst(once('bollard', lambda b: (b.lathe((0, 0, 0), [(0.12, 0), (0.12, 0.06), (0.08, 0.12), (0.075, 0.72), (0.1, 0.76), (0.1, 0.82), (0.03, 0.9)], m['dark'], 14), b.lathe((0, 0, 0.62), [(0.079, 0), (0.079, 0.06)], m['yellow'], 14, caps=False))), loc, 0, 1, 'street')


def bike(loc, rz, col=0xff4d4d, lean=8):
    m = mt()

    def f(b):
        fm = plain('bike_%06x' % col, col, 0.3, coat=0.8); R = rotx(math.pi / 2)
        for x in (-0.52, 0.52): b.lathe((x, 0, 0.34), [(0.31, -0.02), (0.34, -0.012), (0.34, 0.012), (0.31, 0.02)], m['black'], 26, caps=False, R=R); b.lathe((x, 0, 0.34), [(0.295, -0.012), (0.31, -0.012), (0.31, 0.012), (0.295, 0.012)], m['steel'], 26, caps=False, R=R); [b.bar((x, 0, 0.34), (x + 0.3 * math.cos(a), 0, 0.34 + 0.3 * math.sin(a)), 0.003, m['steel'], 4) for a in [k * math.pi / 7 for k in range(14)]]
        A, B_, C, D = (-0.52, 0, 0.34), (-0.05, 0, 0.32), (-0.2, 0, 0.78), (0.36, 0, 0.8)
        for p, q in ((A, B_), (A, C), (B_, C), (B_, D), (C, D), (D, (0.52, 0, 0.34))): b.bar(p, q, 0.018, fm, 8)
        b.bar(C, (-0.23, 0, 0.9), 0.014, m['steel'], 6); b.box((-0.24, 0, 0.92), (0.26, 0.13, 0.05), m['black'], 0.02); b.bar(D, (0.33, 0, 0.95), 0.014, m['steel'], 6); b.bar((0.33, -0.24, 0.96), (0.33, 0.24, 0.96), 0.013, m['steel'], 6); [b.bar((0.33, s * 0.16, 0.96), (0.27, s * 0.26, 0.96), 0.018, m['black'], 6) for s in (-1, 1)]
        b.cyl((-0.05, 0, 0.32), 0.08, 0.02, m['steel'], 16, 'y'); b.box((0.5, 0, 0.82), (0.26, 0.32, 0.2), m['wood'], 0.01)
    o = inst(once('bike_%06x' % col, f), loc, rz, 1, 'street'); o.rotation_euler[0] = math.radians(lean); return o


def rack(loc, rz):
    m = mt()
    return inst(once('rack', lambda b: [b.pipe([(x, -0.35, 0)] + [(x, -0.35 * math.cos(a), 0.55 + 0.28 * math.sin(a)) for a in [k * math.pi / 8 for k in range(9)]] + [(x, 0.35, 0)], 0.025, m['steel'], 8) for x in (-0.8, 0, 0.8)]), loc, rz, 1, 'street')


def busstop(loc, rz):
    m = mt()

    def f(b):
        gl = pane('busglass', (0.85, 0.95, 1), 0.08)
        for x in (-1.9, 1.9): [b.box((x, y, 1.25), (0.09, 0.09, 2.5), m['dark']) for y in (0.62, -0.5)]
        b.box((0, 0.05, 2.55), (4.2, 1.6, 0.1), m['green'], 0.03); b.box((0, -0.74, 2.5), (4.2, 0.05, 0.24), m['green'], 0.01); b.box((0, 0.05, 2.47), (3.4, 0.16, 0.05), glow('bus_tube', 0xeaf4ff, 7, 0.2, body=(1, 1, 1)), 0.01)
        b.quad([(-1.85, 0.62, 0.35), (1.85, 0.62, 0.35), (1.85, 0.62, 2.4), (-1.85, 0.62, 2.4)], gl); [b.box((x, 0.62, 1.4), (0.05, 0.05, 2.1), m['dark']) for x in (-0.6, 0.6)]; b.quad([(-1.9, -0.4, 0.35), (-1.9, 0.6, 0.35), (-1.9, 0.6, 2.4), (-1.9, -0.4, 2.4)], gl)
        for i in range(4): b.box((-0.45, 0.18 + 0.1 * i, 0.5), (2.2, 0.08, 0.04), m['wood'], 0.01)
        for x in (-1.3, 0.4): b.box((x, 0.33, 0.25), (0.06, 0.4, 0.46), m['dark'])
        b.box((1.9, 0.05, 1.25), (0.16, 1.15, 1.9), m['dark'], 0.02)
        for s in (-1, 1): b.box((1.9 + s * 0.085, 0.05, 1.25), (0.01, 1.0, 1.7), glow('bus_ad', 0xffd9e8, 2.2, 0.5), 0)
        for s in (-1, 1):   # advert: pizza slice drawn in relief
            x = 1.9 + s * 0.095; b.cyl((x, 0.05, 1.45), 0.36, 0.012, plain('ad_crust', 0xc98a4b, 0.6), 24, 'x'); b.cyl((x + s * 0.006, 0.05, 1.45), 0.31, 0.012, plain('ad_cheese', 0xffc93c, 0.5), 24, 'x'); [b.cyl((x + s * 0.012, 0.05 + 0.18 * math.cos(a), 1.45 + 0.18 * math.sin(a)), 0.055, 0.012, m['red'], 12, 'x') for a in (0.4, 1.7, 2.9, 4.1, 5.3)]; b.box((x, 0.05, 0.75), (0.012, 0.8, 0.16), m['red'], 0)
        b.bar((2.42, -0.5, 0), (2.42, -0.5, 2.9), 0.04, m['steel'], 10); b.cyl((2.42, -0.5, 2.7), 0.3, 0.05, m['blue'], 24, 'x'); b.box((2.42, -0.54, 1.6), (0.32, 0.03, 0.55), m['white'], 0.01)
    a = math.radians(rz); lamp('AREA', 'busstop', (loc[0], loc[1], loc[2] + 2.4), 45, 0xe3f0ff, 1.6); return inst(once('busstop', f), loc, rz, 1, 'street')


def cafe(loc, rz, col=(0xe63946, 0xfff4e3), umbrella=True):
    """Round table, two bistro chairs, striped umbrella, cups."""
    m = mt()

    def f(b):
        b.cyl((0, 0, 0.68), 0.4, 0.035, m['white'], 26); b.bar((0, 0, 0), (0, 0, 0.68), 0.03, m['dark'], 8); b.cyl((0, 0, 0.02), 0.22, 0.03, m['dark'], 18)
        for s in (-1, 1):
            x = s * 0.95; b.cyl((x, 0, 0.38), 0.21, 0.035, m['wood'], 20); [b.bar((x + dx * 0.15, dy * 0.15, 0.37), (x + dx * 0.2, dy * 0.2, 0), 0.013, m['dark'], 6) for dx in (-1, 1) for dy in (-1, 1)]
            P = [(x + s * 0.18 * math.cos(t) * 1.0, 0.2 * math.sin(t), 0.38 + 0.45 * math.cos(t) ** 0.4 if math.cos(t) > 0 else 0.38) for t in [(-0.5 + k / 10) * math.pi for k in range(11)]]; b.pipe(P, 0.014, m['dark'], 6); b.bar((x + s * 0.2, 0, 0.83), (x + s * 0.2, 0, 0.39), 0.012, m['dark'], 5)
        b.cyl((0.16, 0.12, 0.74), 0.04, 0.08, m['white'], 12); b.cyl((-0.15, -0.1, 0.74), 0.04, 0.08, m['white'], 12); b.cyl((-0.12, 0.17, 0.705), 0.1, 0.015, m['white'], 16); b.box((-0.12, 0.17, 0.74), (0.1, 0.07, 0.05), m['yellow'], 0.01)
        if umbrella:
            b.bar((0, 0, 0.7), (0, 0, 2.55), 0.022, m['wood'], 8); m1, m2 = plain('um_%06x' % col[0], col[0], 0.85, bump=0.3, bscale=300), plain('um_%06x' % col[1], col[1], 0.85, bump=0.3, bscale=300); n = 8
            for i in range(n):
                a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; mm = m1 if i % 2 else m2; p0, p1 = (1.15 * math.cos(a0), 1.15 * math.sin(a0), 2.05), (1.15 * math.cos(a1), 1.15 * math.sin(a1), 2.05)
                b.tri([p0, p1, (0, 0, 2.55)], mm); b.tri([p1, p0, (0, 0, 2.54)], mm); b.quad([(p0[0], p0[1], 1.9), (p1[0], p1[1], 1.9), p1, p0], mm); b.quad([(p1[0], p1[1], 1.9), (p0[0], p0[1], 1.9), p0, p1], mm); b.bar((0, 0, 2.5), p0, 0.008, m['wood'], 4)
            b.ball((0, 0, 2.58), 0.04, m['wood'], 8, 5)
    return inst(once('cafe_%06x_%d' % (col[0], umbrella), f), loc, rz, 1, 'street')


def planter(loc, rz=0, col='pink', s=1.0):
    m = mt()

    def f(b):
        b.box((0, 0, 0.26), (1.3, 0.55, 0.5), m['conc'], 0.04); b.box((0, 0, 0.52), (1.4, 0.65, 0.07), m['conc'], 0.02); rng = np.random.default_rng(3); NA.leaves(b, [((x, 0, 0.68), 0.3, 0.75) for x in (-0.42, 0, 0.42)], 900, 0.1, NA.leaf_mat('lf_round', 0x2f7d32, 0x8bc34a), rng)
        for _ in range(60): x = rng.uniform(-0.6, 0.6); b.ball((x, rng.uniform(-0.25, 0.25), 0.88 + rng.uniform(-0.05, 0.08)), 0.045, plain('c_flw_' + col, NA.FLOWERS[col], 0.55), 6, 4)
    return inst(once('planter' + col, f), loc, rz, s, 'street')


def kiosk(loc, rz):
    """Newsstand: hexagonal roof, hatch with magazines and snacks."""
    m = mt(); b = Batch('kiosk'); gn = m['green']; g2 = [plain('good%d' % i, c, 0.45) for i, c in enumerate((0xe63946, 0xf4a261, 0x2a9d8f, 0x457b9d, 0xe9c46a, 0x8ac926, 0xff70a6, 0xffffff, 0x6a4c93, 0x1982c4))]; rnd = random.Random(3)
    b.box((0, 0, 0.08), (2.8, 2.0, 0.16), m['conc']); b.box((0, 0, 0.65), (2.6, 1.8, 1.0), gn, 0.03); [b.box((sx * 1.24, sy * 0.84, 1.7), (0.12, 0.12, 1.3), gn) for sx in (-1, 1) for sy in (-1, 1)]; b.box((0, 0.84, 1.7), (2.5, 0.06, 1.3), gn); b.box((0, -1.05, 1.16), (2.6, 0.5, 0.05), m['wood']); b.box((0, 0, 2.4), (3.3, 2.7, 0.12), gn, 0.03); b.prism([(-1.65, -1.35), (1.65, -1.35), (1.65, 1.35), (-1.65, 1.35)], 2.46, 2.5, gn)
    P = [(-1.6, -1.3, 2.5), (1.6, -1.3, 2.5), (1.6, 1.3, 2.5), (-1.6, 1.3, 2.5)]; [b.tri([P[i], P[(i + 1) % 4], (0, 0, 3.15)], m['copper']) for i in range(4)]; b.ball((0, 0, 3.2), 0.1, m['yellow'], 10, 6)
    for lv in range(3): b.box((0, 0.6 - 0.05 * lv, 1.3 + 0.36 * lv), (2.3, 0.3, 0.03), m['wood'], 0); [b.box((-1.05 + 0.19 * i, 0.52, 1.46 + 0.36 * lv), (0.16, 0.02, 0.26), rnd.choice(g2), 0) for i in range(12)]
    for i in range(12): b.box((-1.1 + 0.2 * i, -1.08 + 0.12 * (i % 2), 1.21), (0.17, 0.24, 0.03 + 0.03 * (i % 3)), g2[i % 10], 0.004)
    for x in (-1.0, 1.0): b.box((x, -0.93, 0.7), (0.45, 0.04, 0.8), m['white'], 0.01); [b.box((x, -0.96, 0.95 - 0.24 * k), (0.36, 0.02, 0.2), g2[(k * 3 + int(x > 0)) % 10], 0) for k in range(3)]
    b.box((0, 0, 2.31), (1.8, 0.1, 0.05), glow('bus_tube', 0xeaf4ff, 7, 0.2, body=(1, 1, 1)), 0); o = b.done(loc, rz, coll='street'); a = math.radians(rz)
    text('NEWS & SNACKS', (loc[0] + 1.37 * math.sin(a), loc[1] - 1.37 * math.cos(a), loc[2] + 2.4), 0.17, glow('kiosk_sign', 0xffe2a8, 4, 0.8), rz, 0.01, c='street'); lamp('AREA', 'kiosk', (loc[0], loc[1], loc[2] + 2.25), 50, 0xffe0b0, 1.2); return o


def foodcart(loc, rz):
    m = mt(); b = Batch('foodcart'); r2 = plain('um_ffd23f', 0xffd23f, 0.85, bump=0.3, bscale=300); r1 = plain('um_e63946', 0xe63946, 0.85, bump=0.3, bscale=300)
    b.box((0, 0, 0.75), (1.7, 0.85, 0.6), m['steel'], 0.03); b.box((0, 0, 1.07), (1.8, 0.95, 0.05), m['steel']); b.box((0, -0.44, 0.75), (1.5, 0.02, 0.42), r1, 0); [b.lathe((0.5, s * 0.5, 0.32), [(0.32, -0.03), (0.32, 0.03)], m['black'], 24, R=rotx(math.pi / 2)) for s in (-1, 1)]; [b.lathe((0.5, s * 0.52, 0.32), [(0.25, -0.03), (0.25, 0.03)], m['yellow'], 18, R=rotx(math.pi / 2)) for s in (-1, 1)]; b.bar((-0.7, 0, 0.45), (-0.7, 0, 0), 0.03, m['steel']); b.pipe([(-0.85, -0.35, 0.95), (-1.2, -0.35, 1.02), (-1.2, 0.35, 1.02), (-0.85, 0.35, 0.95)], 0.02, m['steel'])
    [b.box((-0.45 + 0.42 * i, 0.05, 1.13), (0.36, 0.5, 0.1), m['steel'], 0.02) for i in range(3)]; bun = plain('bun', 0xd9964f, 0.6); sau = plain('sausage', 0xb5402a, 0.35, coat=0.4)
    for i in range(4): b.bar((-0.5 + 0.13 * i, -0.28, 1.14), (-0.5 + 0.13 * i, -0.06, 1.14), 0.04, bun, 8); b.bar((-0.5 + 0.13 * i, -0.3, 1.18), (-0.5 + 0.13 * i, -0.04, 1.18), 0.022, sau, 8)
    for x, c in ((0.5, 'red'), (0.62, 'yellow')): b.cyl((x, -0.3, 1.18), 0.035, 0.18, m[c], 10); b.lathe((x, -0.3, 1.27), [(0.03, 0), (0.006, 0.07)], m[c], 8)
    b.bar((0.2, 0.2, 1.05), (0.2, 0.2, 2.82), 0.025, m['steel'], 8); n = 8
    for i in range(n): a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; mm = r1 if i % 2 else r2; p0, p1 = (0.2 + 1.25 * math.cos(a0), 0.2 + 1.25 * math.sin(a0), 2.32), (0.2 + 1.25 * math.cos(a1), 0.2 + 1.25 * math.sin(a1), 2.32); b.tri([p0, p1, (0.2, 0.2, 2.87)], mm); b.tri([p1, p0, (0.2, 0.2, 2.86)], mm); b.quad([(p0[0], p0[1], 2.17), (p1[0], p1[1], 2.17), p1, p0], mm)
    o = b.done(loc, rz, coll='street'); a = math.radians(rz); text('HOT DOGS', (loc[0] + 0.46 * math.sin(a), loc[1] - 0.46 * math.cos(a), loc[2] + 0.75), 0.2, plain('f_yellow', 0xf5b81c, 0.4), rz, 0.006, c='street'); return o


def fountain(loc):
    """Three-tier stone fountain, 9 m across, with standing water, falling sheets and jets."""
    m = mt(); b = Batch('fountain'); st = m['stone']; seg = 64
    b.lathe((0, 0, 0), [(4.75, 0), (4.75, 0.14), (4.55, 0.14)], st, seg, caps=False); b.lathe((0, 0, 0), [(4.4, 0.0), (4.4, 0.55), (4.5, 0.6), (4.5, 0.72), (3.85, 0.72), (3.85, 0.08)], st, seg, caps=False); b.lathe((0, 0, 0.06), [(3.9, 0), (3.9, 0.03)], plain('f_pooltile', 0x2aa6b8, 0.3), seg)
    b.smooth_lathe((0, 0, 0), [(0.9, 0.05), (0.75, 0.3), (0.45, 0.6), (0.4, 1.1), (0.6, 1.4), (1.5, 1.62), (1.9, 1.85), (1.95, 1.98), (1.85, 1.98), (1.5, 1.78), (0.4, 1.7)], st, 40)
    b.smooth_lathe((0, 0, 0), [(0.35, 1.7), (0.25, 2.0), (0.22, 2.5), (0.35, 2.7), (0.85, 2.85), (1.02, 3.02), (1.0, 3.1), (0.92, 3.08), (0.6, 2.95), (0.2, 2.9)], st, 32); b.smooth_lathe((0, 0, 0), [(0.2, 2.9), (0.13, 3.2), (0.2, 3.4), (0.28, 3.5), (0.12, 3.62), (0.16, 3.8), (0.001, 4.05)], st, 20)
    w = water(); b.lathe((0, 0, 0.5), [(3.84, 0), (3.84, 0.02)], w, seg); b.lathe((0, 0, 1.86), [(1.84, 0), (1.84, 0.015)], w, 36); b.lathe((0, 0, 3.0), [(0.92, 0), (0.92, 0.012)], w, 28)
    s = spray(); rng = np.random.default_rng(2)
    for R0, R1, z0, z1, n in ((1.93, 2.35, 1.96, 0.52, 46), (1.0, 1.25, 3.06, 1.88, 26)):        # falling strands
        for i in range(n):
            a = 2 * math.pi * (i + rng.uniform(-0.3, 0.3)) / n; P = [((R0 + (R1 - R0) * t) * math.cos(a), (R0 + (R1 - R0) * t) * math.sin(a), z0 + (z1 - z0) * t * t) for t in (0, 0.25, 0.5, 0.75, 1)]; b.pipe(P, rng.uniform(0.012, 0.03), s, 5)
    for i in range(12):                                                                         # arcs from the rim
        a = 2 * math.pi * i / 12; P = [((3.7 - 1.75 * t) * math.cos(a), (3.7 - 1.75 * t) * math.sin(a), 0.6 + 4.4 * t * (1 - t) * 1.0) for t in np.linspace(0, 1, 12)]; b.pipe(P, 0.02, s, 5); [b.ball(np.array(P[k]) + rng.normal(size=3) * 0.05, rng.uniform(0.012, 0.03), s, 5, 3) for k in range(3, 12) for _ in range(2)]
    [b.ball((0.05 * rng.normal(), 0.05 * rng.normal(), 4.05 + 0.5 * rng.random()), rng.uniform(0.015, 0.035), s, 5, 3) for _ in range(40)]
    o = b.done(loc, 0, coll='plaza')
    for i in range(8): a = 2 * math.pi * (i + 0.5) / 8; lamp('POINT', 'poollight', (loc[0] + 3.0 * math.cos(a), loc[1] + 3.0 * math.sin(a), loc[2] + 0.62), 26, 0x5fd8ff, 0.12)
    for i in range(4): a = 2 * math.pi * (i + 0.25) / 4; lamp('SPOT', 'fountainup', (loc[0] + 2.6 * math.cos(a), loc[1] + 2.6 * math.sin(a), loc[2] + 0.66), 90, 0x9fe6ff, 0.1, 60, aim=(loc[0], loc[1], loc[2] + 3.2))
    return o


def water():
    if 'water' in bpy.data.materials: return bpy.data.materials['water']
    from .kit import _noise
    m = bpy.data.materials.new('water'); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*lin(0x1f9fb8), 1); p.inputs['Roughness'].default_value = 0.04; p.inputs['Specular IOR Level'].default_value = 0.6
    pos = nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']; b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.35; b.inputs['Distance'].default_value = 0.05; nt.links.new(_noise(nt, 3.2, 3, 0.6, pos), b.inputs['Height']); nt.links.new(b.outputs[0], p.inputs['Normal']); return m


def spray():
    m = plain('spray', (0.85, 0.95, 1.0), 0.12, vary=0.0); p = m.node_tree.nodes['Principled BSDF']; p.inputs['Alpha'].default_value = 0.55; p.inputs['Emission Color'].default_value = (0.6, 0.85, 1, 1); p.inputs['Emission Strength'].default_value = 0.08; return m


def gazebo(loc):
    m = mt(); b = Batch('gazebo'); wh = m['white']; n = 8; R = 2.7; P = [(R * math.cos(2 * math.pi * (i + 0.5) / n), R * math.sin(2 * math.pi * (i + 0.5) / n)) for i in range(n)]; S = lambda k: [(x * k, y * k) for x, y in P]
    b.prism(S(1.12), 0, 0.22, m['stone']); b.prism(S(1.02), 0.22, 0.5, m['stone']); b.prism(S(0.98), 0.5, 0.55, m['wood'])
    for i, (x, y) in enumerate(P):
        b.lathe((x, y, 0.55), [(0.14, 0), (0.14, 0.12), (0.08, 0.2), (0.075, 2.3), (0.13, 2.4), (0.13, 2.5)], wh, 12); q = P[(i + 1) % n]
        if i != 5:   # railing except at the entrance (facing the fountain)
            b.bar((x, y, 1.35), (*q, 1.35), 0.035, wh, 8); b.bar((x, y, 0.75), (*q, 0.75), 0.025, wh, 6); [b.bar((x + (q[0] - x) * t, y + (q[1] - y) * t, 0.75), (x + (q[0] - x) * t, y + (q[1] - y) * t, 1.35), 0.016, wh, 5) for t in [k / 11 for k in range(1, 11)]]
        b.bar((x, y, 3.0), (*q, 3.0), 0.07, wh, 8); [b.pipe([(x, y, 2.55), (x + (q[0] - x) * 0.13 * s if s > 0 else x, y + (q[1] - y) * 0.13 if s > 0 else y, 2.85)], 0.02, wh, 5) for s in (1,)]
    C = S(1.16); rf = plain('gaz_roof', 0xc8443a, 0.6, bump=0.3, bscale=30); rf2 = plain('gaz_roof2', 0xf3e4cf, 0.6, bump=0.3, bscale=30)
    for i in range(n):
        p, q = C[i], C[(i + 1) % n]; pr = [(1.0, 3.02), (0.55, 3.75), (0.22, 4.15), (0.0, 4.5)]; mm = rf if i % 2 else rf2
        for (k0, z0), (k1, z1) in zip(pr[:-1], pr[1:]):
            if k1 > 0: b.quad([(p[0] * k0, p[1] * k0, z0), (q[0] * k0, q[1] * k0, z0), (q[0] * k1, q[1] * k1, z1), (p[0] * k1, p[1] * k1, z1)], mm)
            else: b.tri([(p[0] * k0, p[1] * k0, z0), (q[0] * k0, q[1] * k0, z0), (0, 0, z1)], mm)
        b.bar((*p, 3.0), (*q, 3.0), 0.05, wh, 8)
        for t in (0.15, 0.4, 0.65, 0.9): b.ball((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, 2.9), 0.045, m['bulb'], 8, 5)
    b.prism(C[::1], 2.98, 3.02, wh); b.ball((0, 0, 4.6), 0.14, m['yellow'], 12, 7); b.box((-1.9, -1.9, 0.0), (0.01, 0.01, 0.01), wh, 0)
    a = 2 * math.pi * 6 / 8; [b.box((2.95 * math.cos(a) * (1 + 0.1 * k), 2.95 * math.sin(a) * (1 + 0.1 * k), 0.36 - 0.17 * k), (1.7, 0.4, 0.17), m['stone'], 0.02, rz=0) for k in range(2)]
    lamp('POINT', 'gazebo', (loc[0], loc[1], loc[2] + 2.7), 160, 0xffc98a, 0.3); return b.done(loc, 0, coll='plaza')


def strings(P, sag=0.7, col='mix'):
    """Festoon lights between consecutive points: cable with a coloured bulb every 45 cm."""
    m = mt(); b = Batch('festoon'); C = [glow('fest%d' % i, c, 16, 0.4) for i, c in enumerate((0xffb347, 0xff5d5d, 0x6fe3ff, 0x8dff8a, 0xff8ae2))]; k = 0
    for p, q in zip(P[:-1], P[1:]):
        p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p); n = int(L / 0.45); pts = [p + (q - p) * t - np.array([0, 0, 4 * sag * t * (1 - t)]) for t in np.linspace(0, 1, n + 1)]; b.pipe(pts, 0.008, m['black'], 4)
        for x in pts[1:-1]: b.cyl(x - [0, 0, 0.035], 0.016, 0.05, m['black'], 6); b.ball(x - [0, 0, 0.09], 0.045, C[k % 5], 8, 6); k += 1
        c = (p + q) / 2 - [0, 0, sag + 0.25]; lamp('POINT', 'festoon', tuple(c), 35, 0xffc890, 0.8)
    return b.done(coll='plaza')


def pole(loc, h=4.6): m = mt(); b = Batch('pole'); b.lathe((0, 0, 0), [(0.14, 0), (0.14, 0.12), (0.06, 0.2), (0.045, h)], m['dark'], 12); b.ball((0, 0, h + 0.04), 0.08, m['yellow'], 10, 6); return b.done(loc, coll='plaza')


def clockpost(loc, rz=0):
    m = mt(); b = Batch('clockpost'); b.lathe((0, 0, 0), [(0.3, 0), (0.3, 0.2), (0.18, 0.35), (0.14, 1.0), (0.18, 1.05), (0.08, 1.2), (0.07, 3.0), (0.16, 3.1)], m['green'], 16); b.cyl((0, 0, 3.6), 0.52, 0.28, m['green'], 32, 'y')
    for s in (-1, 1):
        b.cyl((0, s * 0.145, 3.6), 0.43, 0.02, glow('clockface', 0xfff2d8, 1.6, 0.1), 32, 'y'); [b.box((0.36 * math.sin(a), s * 0.158, 3.6 + 0.36 * math.cos(a)), (0.025, 0.01, 0.07), m['black'], 0, R=roty(a)) for a in [k * math.pi / 6 for k in range(12)]]; b.bar((0, s * 0.165, 3.6), (0.12, s * 0.165, 3.79), 0.016, m['black'], 5); b.bar((0, s * 0.165, 3.6), (-0.3, s * 0.165, 3.68), 0.012, m['black'], 5)
    b.lathe((0, 0, 4.1), [(0.18, 0), (0.05, 0.2), (0.001, 0.4)], m['yellow'], 12); return b.done(loc, rz, coll='street')


def treepit(loc, kind, s=1.0, rnd=random):
    m = mt()

    def f(b):
        b.box((0, 0, 0.01), (1.3, 1.3, 0.02), plain('soil', 0x4a3524, 0.95, bump=0.8, bscale=25), 0)
        for sx in (-1, 1): b.box((sx * 0.68, 0, 0.03), (0.08, 1.44, 0.07), m['dark'], 0.01); b.box((0, sx * 0.68, 0.03), (1.44, 0.08, 0.07), m['dark'], 0.01)
        for i in range(-4, 5):
            for s_ in (-1, 1): b.box((i * 0.14, s_ * 0.45, 0.035), (0.05, 0.38, 0.02), m['dark'], 0)
    inst(once('treepit', f), loc, 0, 1, 'street'); return NA.tree(kind, loc, s, rnd)


def litter(cells, rnd, z=0.156):
    """Small street life: fallen leaves, paper, cans, bottle tops - the third layer of detail."""
    b = Batch('litter'); lf = [plain('ltr%d' % i, c, 0.8) for i, c in enumerate((0xd9822b, 0xc7431f, 0xe3b93a, 0x8a9a3a, 0xb06a2c))]; pp = [plain('ltp%d' % i, c, 0.7) for i, c in enumerate((0xf4f1ea, 0xe63946, 0x4ea8de))]
    for x, y, n in cells:
        for _ in range(n):
            px, py, a = x + rnd.gauss(0, 1.1), y + rnd.gauss(0, 0.6), rnd.uniform(0, 6.28); r = rnd.random()
            if 10.0 < py < 30.0 and not 26.1 < px < 29.9: py = 9.9 - 0.3 * r                              # blown against the shop fronts, not through them
            if 33.0 < px < 48.0 and -23.0 < py < -10.0: py = -9.9 + 0.3 * r
            if r < 0.9:
                s = rnd.uniform(0.04, 0.085); c, d = math.cos(a) * s, math.sin(a) * s; b.quad([(px - c, py - d, z + 0.004), (px + d * 0.5, py - c * 0.5, z + 0.012), (px + c, py + d, z + 0.006), (px - d * 0.5, py + c * 0.5, z + 0.016)], rnd.choice(lf))
            elif r < 0.97: b.box((px, py, z + 0.006), (0.14, 0.1, 0.008), rnd.choice(pp), 0, rz=math.degrees(a))
            else: b.cyl((px, py, z + 0.03), 0.03, 0.11, rnd.choice(pp[1:]), 10, 'x')
    return b.done(coll='street')
