"""Brickville Mall inside: skylit nave with fountain, palms, kiosks and a pair of running escalators; eight fitted shops, upper gallery with window displays, food court with three counters. 'day' = skylight, 'night' = shop windows."""
from .props import *
from .food import *
from .places import palm
from . import cinema as CI

CX, N0, N1 = 20.5, 13.5, 27.5
UP = 4.74                                                                         # upper floor
VIEWS = {'street': ((20.5, -13.5, 2.4), (20.5, 0, 5.2), 15, 16 / 9), 'front': ((23.3, 2.0, 2.9), (18.9, 16.0, 2.5), 15, 16 / 9), 'nave': ((15.2, 3.6, 1.75), (26.0, 15.5, 2.3), 15, 16 / 9), 'food': ((25.9, 20.3, 2.3), (16.4, 31.0, 1.0), 15, 16 / 9), 'gallery': ((15.4, 27.0, 6.6), (22.6, 8.5, 4.0), 15, 16 / 9), 'kicks': ((13.0, 5.9, 1.9), (7.3, 11.2, 1.2), 15, 16 / 9), 'bling': ((28.0, 27.0, 1.9), (33.6, 32.4, 1.0), 15, 16 / 9), 'duo': ((20.55, 25.9, UP + 1.5), (20.6, 18.0, UP + 1.42), 16, 9 / 16)}
DUO = [('brutus', 'Idle_Talking_Loop', 20, (21.55, 20.6, UP), 194, 'happy', (0, 0)), ('bix', 'Idle_Talking_Loop', 46, (19.45, 20.9, UP), 168, 'scheming', (-0.2, 0.2))]
FILL, EXP, GLOW, OUT = {'day': 1.0, 'night': 0.8}, {'day': -0.1, 'night': -0.3}, 0.6, {'day': 1.6}
EY0, EY1, TR = 9.6, 17.4, 0.40                                                    # escalators: ramp from EY0 to EY1, tread depth
SHOPS = [('KICKS & CO', 0xe63946), ('PLUGGED IN', 0x2b6fc4), ('GLOW UP', 0xe86aa0), ('FLUFF FACTORY', 0xb5793f), ('SOCKS ONLY', 0xff7f51), ('THREADS', 0x18a7a0), ('PAGE ONE', 0x6a4c93), ('BLING-ISH', 0xc9a227)]
SY = [5.4, 12.35, 19.3, 26.25, 33.2]                                              # shop fronts along the nave


def m_():
    d = CI.m_(); fm()
    if 'wall_m' not in d: d.update(railglass=pane('railglass', (0.95, 0.99, 1.0), 0.05, 0.09), wall_m=plain('i_mw', 0xf5f1e8, 0.5, coat=0.1, bump=0.1, bscale=30), copper2=plain('i_cop', 0xc77a4a, 0.28, metal=0.85), stoneL=plain('i_mstone', 0xeee8dc, 0.22, coat=0.35, vary=0.1), stoneD2=plain('i_mstoned', 0xd6c9b4, 0.24, coat=0.35, vary=0.12), oakl=pbr('i_moak', 'laminate_floor_02', 0.6, tint=0xecc797, grey=True, dirt=0.05, dirt_h=0), comb=plain('i_comb', 0x9aa2aa, 0.35, metal=0.8), stepm=plain('i_stepm', 0x4a5058, 0.45, metal=0.5), stepy=plain('i_stepy', 0xffd23f, 0.5), panelw=glow('i_panw', 0xfff4e2, 2.6, 3.2), signw=glow('i_signw', 0xffffff, 3.0, 3.4), fur=plain('i_fur', 0xb5793f, 0.95, bump=0.9, bscale=50), fur2=plain('i_fur2', 0xe8c79a, 0.95, bump=0.9, bscale=50), skinm=plain('i_manneq', 0xe9e2d6, 0.35, coat=0.3), tray=plain('i_tray', 0xc0392b, 0.45), velv=plain('i_navyv', 0x1a2a5a, 0.85, bump=0.4, bscale=190), gold2=plain('i_gold2', 0xf0c040, 0.15, metal=1.0), gem1=plain('i_gem1', 0x40c0ff, 0.03, coat=1.0), gem2=plain('i_gem2', 0xff4080, 0.03, coat=1.0), gem3=plain('i_gem3', 0x50e090, 0.03, coat=1.0), waterj=pane('i_jet', (0.75, 0.92, 1.0), 0.05))
    return d


col = lambda h: plain(f'i_c{h:06x}', h, 0.55, coat=0.1)


# ------------------------------------------------------------------ escalator: every step is its own part, its height follows its place
def ramp(y):
    """Height of a tread whose middle is at y: flat, soft bend, 30 degrees, soft bend, flat."""
    L = EY1 - EY0; u = min(1, max(0, (y - EY0) / L)); e = 0.11
    f = u * u / (2 * e) if u < e else e / 2 + (u - e) if u < 1 - e else e / 2 + (1 - 2 * e) + (e / 2 - (1 - u) ** 2 / (2 * e))
    return UP * f / (1 - e)


def step_at(o, phase):
    """phase in treads (0..1 repeats)."""
    o['phase'] = float(phase); y = o['y0'] + TR * ((phase * o['dir']) % 1.0); o.location = (o['at'][0] + o['way'][0] * y, o['at'][1] + o['way'][1] * y, o['at'][2] + ramp(y))


def run(f0, f1, fps=24, speed=0.5):
    """Both escalators run from f0 to f1 (speed in m/s along the floor): one key per frame, straight between them."""
    for o in [q for q in bpy.data.objects if 'escstep' in q]:
        a = o.rotation_euler.z - math.pi; w = (-math.sin(a), math.cos(a), 0.0); y = o['y0'] + TR * ((o['phase'] * o['dir']) % 1.0); o['way'] = w; o['at'] = [o.location.x - w[0] * y, o.location.y - w[1] * y, o.location.z - ramp(y)]          # where the building stands now
        for f in range(f0, f1 + 1): step_at(o, (f - f0) / fps * speed / TR); o.keyframe_insert('location', frame=f)
        for c in o.animation_data.action.fcurves if hasattr(o.animation_data.action, 'fcurves') else o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for k in c.keyframe_points: k.interpolation = 'CONSTANT'


import bpy


def escalators(P):
    d = m_(); n0, n1 = -3, int((EY1 - EY0) / TR) + 3; src = None; w = 1.62
    for s, up in ((-1, 1), (1, -1)):
        cx = CX + s * 1.12
        for i in range(n0, n1):
            if src is None:
                b = P.B('step'); b.bz(-w / 2, w / 2, -TR / 2 + 0.002, TR / 2 - 0.002, -0.34, 0, d['stepm'], 0); [b.bz(-w / 2 + 0.05 + 0.0535 * k, -w / 2 + 0.08 + 0.0535 * k, -TR / 2 + 0.03, TR / 2 - 0.02, 0, 0.006, d['comb'], 0) for k in range(29)]; b.bz(-w / 2, w / 2, -TR / 2 + 0.001, -TR / 2 + 0.028, -0.002, 0.007, d['stepy'], 0); [b.bz(*sorted((q * w / 2, q * (w / 2 - 0.035))), -TR / 2 + 0.028, TR / 2 - 0.004, 0, 0.007, d['stepy'], 0) for q in (-1, 1)]; o = src = P.put(b); o.rotation_euler = (0, 0, math.pi)
            else: o = P.copy(src, (0, 0, 0), 180)
            o['escstep'], o['dir'], o['y0'], o['at'] = 1, up, EY0 + TR * (i + 0.5), list(P.w((cx, 0, -0.003))); o['way'] = [float(q - v) for q, v in zip(P.w((cx, 1, 0)), P.w((cx, 0, 0)))]; o.name = 'mall_escstep'; o.location = (0, 0, 0); step_at(o, 0.0)
    b = P.B('escal'); F = np.array([[0, 0, 1.0], [1.0, 0, 0], [0, 1.0, 0]]); ys = np.linspace(EY0 - 1.5, EY1 + 1.5, 46); H = [(float(y), ramp(float(y))) for y in ys]
    for s in (-1, 1):
        cx = CX + s * 1.12
        for q in (-1, 1):
            x0, x1 = sorted((cx + q * (w / 2 + 0.008), cx + q * (w / 2 + 0.22)))
            for (ya, za), (yb, zb) in zip(H[:-1], H[1:]): b.prism([(ya, max(0, za - 0.52)), (yb, max(0, zb - 0.52)), (yb, zb + 0.13), (ya, za + 0.13)], x0, x1, d['steel'], R=F)
            xg = cx + q * (w / 2 + 0.114); b.quad and [b.quad([(xg, ya, za + 0.13), (xg, yb, zb + 0.13), (xg, yb, zb + 0.95), (xg, ya, za + 0.95)], d['railglass']) for (ya, za), (yb, zb) in zip(H[:-1], H[1:])]
            R = [(xg, y, z + 0.99) for y, z in H]; e0 = [(xg, H[0][0] - 0.42 * math.sin(t), H[0][1] + 0.56 + 0.43 * math.cos(t)) for t in [math.pi * k / 8 for k in range(1, 9)]][::-1]; e1 = [(xg, H[-1][0] + 0.42 * math.sin(t), H[-1][1] + 0.56 + 0.43 * math.cos(t)) for t in [math.pi * k / 8 for k in range(1, 9)]]; b.pipe([*e0, *R, *e1], 0.042, d['blackrub'], 10)
            for E, sg in ((e0, -1), (e1, 1)): yy, zz = H[0 if sg < 0 else -1]; b.prism([(yy, zz + 0.13)] + [(p[1], p[2]) for p in (E if sg > 0 else E[::-1])], -0.006, 0.006, d['shopglass'], R=F, off=(xg, 0, 0)) if False else None
            [b.box((x_, y, ramp(y) + 0.2), (0.012, 0.3, 0.05), d['tube'], 0.002) for y in np.arange(EY0 - 0.8, EY1 + 0.8, 1.1) for x_ in (cx + q * (w / 2 + 0.002),)]
        for (ya, za), (yb, zb) in zip(H[:-1], H[1:]): b.quad([(cx - w / 2 - 0.2, ya, za - 0.527), (cx - w / 2 - 0.2, yb, zb - 0.527), (cx + w / 2 + 0.2, yb, zb - 0.527), (cx + w / 2 + 0.2, ya, za - 0.527)], d['wall_m']) if za > 0.6 else None
        for y0, y1, z in ((EY0 - 1.9, EY0 - TR * 2.02, 0), (EY1 + TR * 1.5, EY1 + 2.1, UP)): b.bz(cx - w / 2, cx + w / 2, y0, y1, z + 0.002, z + 0.014, d['comb'], 0); [b.bz(cx - w / 2 + 0.03 + 0.1 * k, cx - w / 2 + 0.05 + 0.1 * k, y0 + 0.05, y1 - 0.05, z + 0.014, z + 0.018, d['stepm'], 0) for k in range(16)]
        b.cyl((cx + 1.12, EY0 - 1.62, 0.55), 0.035, 0.02, d['red'], 16, 'y')
    P.put(b); P.snap('stand', (CX - 1.12, EY0 - 1.45, 0), 180, note='escalator, bottom'); P.snap('stand', (CX - 1.12, EY1 + 1.7, UP), 180, note='escalator, top')


# ------------------------------------------------------------------ goods
def sneaker(b, x, y, z, rz, m, s=1.0):
    """Shoe 0.24 m long, toe towards local -y."""
    d = m_(); b.push((x, y, z), rz); w = d['whiteP']; b.box((0, 0, 0.016 * s), (0.092 * s, 0.25 * s, 0.032 * s), w, 0.012 * s); b.box((0, 0.045 * s, 0.075 * s), (0.08 * s, 0.14 * s, 0.09 * s), m, 0.022 * s); b.box((0, -0.06 * s, 0.05 * s), (0.084 * s, 0.12 * s, 0.05 * s), m, 0.02 * s); b.box((0, -0.105 * s, 0.038 * s), (0.086 * s, 0.035 * s, 0.03 * s), w, 0.012 * s); [b.box((0, (-0.05 + 0.025 * i) * s, (0.078 + 0.011 * i) * s), (0.05 * s, 0.008 * s, 0.006 * s), w, 0) for i in range(3)]; [b.box((q * 0.042 * s, 0.03 * s, 0.07 * s), (0.004 * s, 0.09 * s, 0.018 * s), w, 0, R=rotx(-0.3)) for q in (-1, 1)]; b.pop()


def teddy(b, x, y, z, rz, s=1.0, m=None, bow='red'):
    d = m_(); f, l = m or d['fur'], d['fur2']; b.push((x, y, z), rz); B_ = lambda p, r, mm, q=1.0: b.ball(tuple(s * k for k in p), s * r, mm, 16 if s > 0.8 else 11, 11 if s > 0.8 else 7, q); B_((0, 0, 0.17), 0.17, f, 1.05); B_((0, -0.075, 0.17), 0.115, l); B_((0, -0.02, 0.43), 0.135, f); [B_((q * 0.1, 0, 0.545), 0.05, f) for q in (-1, 1)]; [B_((q * 0.1, -0.025, 0.545), 0.032, l) for q in (-1, 1)]; B_((0, -0.12, 0.4), 0.06, l); B_((0, -0.178, 0.42), 0.018, d['dark']); [B_((q * 0.05, -0.138, 0.465), 0.016, d['dark']) for q in (-1, 1)]
    [(B_((q * 0.17, -0.05, 0.25), 0.062, f), B_((q * 0.2, -0.11, 0.19), 0.055, f), B_((q * 0.11, -0.16, 0.06), 0.068, f), B_((q * 0.115, -0.215, 0.07), 0.045, l)) for q in (-1, 1)]; [b.box((q * 0.045 * s, -0.125 * s, 0.3 * s), (0.07 * s, 0.03 * s, 0.05 * s), d[bow], 0.01 * s, R=roty(q * 0.3)) for q in (-1, 1)]; b.pop()


def sockp(b, x, y, z, m1, m2, s=1.0):
    """A pair of socks hanging flat, facing -y."""
    for i in (0, 1): X = x + 0.02 * i; Y = y + 0.012 * i; b.box((X, Y, z - 0.1 * s), (0.075 * s, 0.01, 0.2 * s), m1, 0.004); b.box((X + 0.035 * s, Y, z - 0.215 * s), (0.145 * s, 0.01, 0.07 * s), m1, 0.004); b.box((X, Y - 0.001, z - 0.012 * s), (0.08 * s, 0.013, 0.035 * s), m2, 0.003); b.box((X, Y - 0.001, z - 0.1 * s), (0.076 * s, 0.012, 0.022 * s), m2, 0)
    b.box((x + 0.01, y - 0.004, z + 0.02 * s), (0.1 * s, 0.006, 0.05 * s), m_()['paper'], 0)


def dummy(b, x, y, z, rz, top, low, s=1.0, hat=None, arm=0.25):
    """Shop dummy in the blocky build of the townsfolk."""
    d = m_(); k = d['skinm']; b.push((x, y, z), rz); b.cyl((0, 0, 0.012), 0.24 * s, 0.024, d['steel'], 24); S_ = lambda c, w, m, r=0.03, R=None: b.box(tuple(q * s for q in c), tuple(q * s for q in w), m, r * s, R=R)
    [S_((q * 0.11, 0, 0.32), (0.17, 0.2, 0.6), low, 0.03) for q in (-1, 1)]; [S_((q * 0.11, -0.03, 0.045), (0.17, 0.28, 0.07), k, 0.02) for q in (-1, 1)]; S_((0, 0, 0.88), (0.5, 0.27, 0.56), top, 0.05); S_((0, 0, 1.36), (0.33, 0.31, 0.36), k, 0.06); [S_((q * 0.34, -0.02, 0.84), (0.14, 0.17, 0.52), top, 0.04, roty(-q * arm)) for q in (-1, 1)]; hat and S_((0, -0.02, 1.57), (0.37, 0.4, 0.09), hat, 0.03); b.pop()


def fill_kicks(P, b, L, D, rnd):
    d = m_(); C = [col(h) for h in (0xe63946, 0x2b6fc4, 0xffc21a, 0x3fb54a, 0x7a4fc0, 0x22262e, 0xff7a2f, 0x18a7a0)]
    b.bz(0.3, L - 0.3, D - 0.06, D, 0.3, 3.0, d['oakl'], 0.01)
    for j in range(5):
        z = 0.55 + 0.5 * j; b.bz(0.3, L - 0.3, D - 0.36, D - 0.06, z - 0.03, z, d['wall_m'], 0.006); b.bar((0.32, D - 0.345, z - 0.038), (L - 0.32, D - 0.345, z - 0.038), 0.007, d['tube'], 5)
        for i in range(int((L - 0.8) / 0.3)): sneaker(b, 0.55 + 0.3 * i, D - 0.21, z, 62 + rnd.uniform(-6, 6), C[(i * 3 + j * 5) % 8])
    for x, a in ((0.1, 1), (L - 0.1, -1)):
        for j in range(4): z = 0.7 + 0.5 * j; b.bz(*sorted((x, x + a * 0.3)), 1.6, D - 0.6, z - 0.03, z, d['wall_m'], 0.006); [sneaker(b, x + a * 0.17, 1.85 + 0.34 * i, z, 90 * a + rnd.uniform(-18, 18) + 40 * a, C[(i + j * 3) % 8]) for i in range(int((D - 2.4) / 0.34))]
    b.box((L * 0.55, 2.9, 0.24), (2.0, 0.55, 0.18), d['cvel'], 0.05); b.box((L * 0.55, 2.9, 0.09), (1.8, 0.4, 0.16), d['cblk'], 0.01); b.box((L * 0.55 - 0.7, 2.25, 0.06), (0.34, 0.2, 0.12), col(0xe63946), 0.004); sneaker(b, L * 0.55 + 0.1, 2.3, 0, 20, C[2]); sneaker(b, L * 0.55 + 0.35, 2.42, 0, -35, C[2]); [b.box((L * 0.55 - 1.5 + 0.03 * (i % 2), 2.9, 0.07 + 0.135 * i), (0.36, 0.24, 0.13), C[(i * 5) % 8], 0.004, rz=rnd.uniform(-8, 8)) for i in range(7)]
    b.box((1.0, 1.1, 0.35), (1.3, 0.75, 0.7), d['wall_m'], 0.02); sneaker(b, 1.0, 1.1, 0.7, 60, C[0], 3.6); counter(P, b, L - 1.35, D - 1.9, d, 0xe63946)


def counter(P, b, x, y, d, c):
    b.bz(x - 0.85, x + 0.85, y - 0.3, y + 0.3, 0, 0.98, d['wall_m'], 0.014); b.bz(x - 0.9, x + 0.9, y - 0.34, y + 0.34, 0.98, 1.02, d['oakl'], 0.01); b.bz(x - 0.75, x + 0.75, y - 0.312, y - 0.3, 0.15, 0.85, col(c), 0.004); b.tills = getattr(b, 'tills', []) + [(x + 0.3, y)]; [b.box((x - 0.55 + 0.03 * i, y + 0.05 * (i % 2), 1.02 + 0.13), (0.02, 0.2, 0.26), col(c), 0.002) for i in range(4)]


def fill_tech(P, b, L, D, rnd):
    d = m_(); b.tv = [((0.95 + 1.62 * i, D - 0.1, 1.65 + 0.98 * j), 1.45, 0.82, (i + 2 * j) % 4) for i in range(int((L - 0.4) / 1.62)) for j in (0, 1)]; [b.box((x, D - 0.05, z), (w + 0.08, 0.09, h + 0.08), d['cblk'], 0.01) for (x, _, z), w, h, _ in b.tv]
    for y in (1.7, 3.5):
        b.bz(1.0, L - 1.6, y - 0.4, y + 0.4, 0.8, 0.86, d['oakl'], 0.012); [b.bz(x - 0.05, x + 0.05, y - 0.35, y + 0.35, 0, 0.8, d['wall_m'], 0.01) for x in (1.2, L - 1.8)]
        for i in range(int((L - 2.9) / 0.36)): x = 1.25 + 0.36 * i; k = (i + int(y)) % 3; b.box((x, y - 0.12, 0.93), (0.02, 0.05, 0.14), d['steel'], 0.004); b.box((x, y - 0.15, 0.985), ((0.085, 0.2, 0.26)[k], 0.012, (0.17, 0.14, 0.17)[k]), d['cblk'], 0.006, R=rotx(-0.25)); b.box((x, y - 0.158, 0.987), ((0.075, 0.185, 0.245)[k], 0.004, (0.155, 0.125, 0.155)[k]), d[('led_y', 'tube', 'panelw')[k]] if k else glow('i_scrb', 0x4fb0ff, 2.2, 2.2), 0, R=rotx(-0.25)); b.cyl((x, y + 0.2, 0.9), 0.035, 0.08, col((0x22262e, 0xe63946, 0xf5f1e8)[i % 3]), 14)
    for q in range(3): x = 0.32; [b.bz(0.08, 0.42, 2.0, D - 0.7, 0.6 + 0.6 * q - 0.03, 0.6 + 0.6 * q, d['wall_m'], 0.006), [b.box((0.25, 2.2 + 0.4 * i, 0.6 + 0.6 * q + 0.13), (0.26, 0.3, 0.26), col((0x1a5fb4, 0xf5f1e8, 0x22262e, 0xffc21a)[(i + q) % 4]), 0.006) for i in range(int((D - 3.0) / 0.4))]]
    b.push((L - 0.9, 1.2, 0)); b.cyl((0, 0, 0.05), 0.2, 0.07, d['cblk'], 26); b.cyl((0, 0, 0.09), 0.12, 0.012, d['steel'], 26); b.ball((0, -0.16, 0.085), 0.012, d['led_y'], 8, 5); b.pop(); counter(P, b, L - 1.35, D - 1.5, d, 0x2b6fc4)


def fill_glow(P, b, L, D, rnd):
    d = m_(); pk = col(0xf6bcd4)
    for i in range(3):
        x = 1.15 + 2.1 * i; b.box((x, D - 0.03, 1.75), (1.75, 0.06, 2.4), pk, 0.02)
        for j in range(4):
            z = 0.8 + 0.5 * j; b.bz(x - 0.82, x + 0.82, D - 0.3, D - 0.06, z - 0.025, z, d['glassc'], 0); b.bar((x - 0.8, D - 0.07, z + 0.42), (x + 0.8, D - 0.07, z + 0.42), 0.007, d['tube'], 5)
            for q in range(11): X = x - 0.74 + 0.148 * q; c = col((0xe86aa0, 0xffd6e6, 0x9ad0a0, 0xf5f1e8, 0xc9a0e8, 0xffb070)[(q // 2 + j + i) % 6]); k = (q + j) % 3; b.cyl((X, D - 0.18, z + (0.05, 0.08, 0.035)[k]), (0.035, 0.024, 0.045)[k], (0.1, 0.16, 0.07)[k], c, 14); b.cyl((X, D - 0.18, z + (0.115, 0.185, 0.08)[k]), (0.022, 0.014, 0.047)[k], 0.03, d['gold2'], 12)
    for x in (1.7, L - 2.2):
        b.lathe((x, 2.6, 0), [(0.4, 0), (0.4, 0.05), (0.08, 0.1), (0.08, 0.86), (0.6, 0.9), (0.6, 0.95)], d['wall_m'], 36); b.cyl((x, 2.6, 1.12), 0.012, 0.36, d['gold2'], 8); b.torus((x, 2.6, 1.42), 0.17, 0.018, d['gold2'], 30, 8) if False else None; b.cyl((x, 2.6, 1.42), 0.18, 0.03, d['gold2'], 30, 'y'); b.cyl((x, 2.581, 1.42), 0.16, 0.006, plain('i_mirr', 0xdfe6ea, 0.03, metal=1.0), 30, 'y')
        for q in range(14): a = 2 * math.pi * q / 14; b.lathe((x + 0.42 * math.cos(a), 2.6 + 0.42 * math.sin(a), 0.95), [(0.028, 0), (0.028, 0.07), (0.012, 0.085), (0.012, 0.11)], col((0xe86aa0, 0xd42a5a, 0xc9a0e8, 0xffb070)[q % 4]), 12); b.cyl((x + 0.3 * math.cos(a), 2.6 + 0.3 * math.sin(a), 0.965), 0.03, 0.03, col((0xffd6e6, 0xf0c39c)[q % 2]), 14)
    b.pics = [('mal_glow', (0.02, 3.6, 1.8), 1.3, 1.82, 90)]; stoolp = (L - 0.9, 4.0); b.lathe((*stoolp, 0), [(0.22, 0), (0.2, 0.02), (0.04, 0.05), (0.04, 0.5), (0.2, 0.52), (0.21, 0.6), (0.0005, 0.62)], pk, 24); counter(P, b, L - 1.35, 1.3, d, 0xe86aa0)


def fill_fluff(P, b, L, D, rnd):
    d = m_(); C = [d['fur'], col(0xf5f1e8), col(0xf6bcd4), col(0x8a6a50), col(0x9ac0e8)]
    for r in range(4):
        for i in range(5 - r):
            for j in range(2 if r < 2 else 1): teddy(b, L * 0.5 + (i - (4 - r) / 2) * 0.46, 2.6 + 0.4 * j, 0.02 + 0.42 * r, rnd.uniform(-14, 14), 0.85, C[(i + r * 2 + j) % 5], ('red', 'blue', 'green')[(i + j) % 3])
        r < 3 and b.box((L * 0.5, 2.8, 0.42 * r + 0.4), (0.46 * (5 - r) - 0.16, 0.7 if r < 1 else 0.34, 0.02), d['glassc'], 0)
    for j in range(4):
        z = 0.5 + 0.62 * j; b.bz(0.3, L - 0.3, D - 0.4, D - 0.02, z - 0.035, z, d['oakl'], 0.006); x = 0.6
        while x < L - 0.6:
            k = rnd.random()
            if k < 0.6: teddy(b, x, D - 0.2, z, rnd.uniform(-12, 12), 0.72, C[rnd.randrange(5)], ('red', 'blue', 'green')[rnd.randrange(3)]); x += 0.36
            elif k < 0.8: [b.box((x + 0.04 * q, D - 0.2, z + 0.05 + 0.1 * q), (0.1, 0.1, 0.1), col((0xe63946, 0xffc21a, 0x2b6fc4)[q]), 0.008, rz=rnd.uniform(-20, 20)) for q in range(3)]; x += 0.3
            else: b.ball((x, D - 0.2, z + 0.12), 0.12, col((0xe63946, 0x2b6fc4)[rnd.randrange(2)]), 16, 10); b.torus((x, D - 0.2, z + 0.12), 0.119, 0.012, col(0xf5f1e8), 24, 6); x += 0.34
    teddy(b, 1.05, 1.35, 0, 24, 3.1, d['fur'], 'red')
    b.torus((L - 1.7, 1.7, 0.02), 0.8, 0.018, d['steel'], 48, 6); b.torus((L - 1.7, 1.7, 0.02), 0.68, 0.018, d['steel'], 48, 6)
    for q in range(4): a = 0.9 + 0.36 * q; x, y = L - 1.7 + 0.74 * math.cos(a), 1.7 + 0.74 * math.sin(a); b.push((x, y, 0.04), math.degrees(a)); b.box((0, 0, 0.09), (0.13, 0.24, 0.1), col((0xe63946, 0x2b6fc4, 0xffc21a, 0x3fb54a)[q]), 0.014); [b.cyl((s * 0.066, t * 0.07, 0.03), 0.032, 0.016, d['cblk'], 12, 'x') for s in (-1, 1) for t in (-1, 1)]; q == 0 and (b.cyl((0, -0.05, 0.18), 0.03, 0.1, d['cblk'], 12), b.box((0, 0.06, 0.19), (0.11, 0.1, 0.1), col(0xe63946), 0.01)); b.pop()
    b.tv = [((L - 1.4, D - 0.45, 2.75), 1.1, 0.62, 3)]; counter(P, b, L - 1.3, 3.9, d, 0xb5793f)


def fill_socks(P, b, L, D, rnd):
    d = m_(); H_ = [0xe63946, 0xff7a2f, 0xffc21a, 0x9ad04a, 0x3fb54a, 0x18a7a0, 0x2b9fe0, 0x2b6fc4, 0x7a4fc0, 0xe86aa0]; b.bz(0.15, L - 0.15, D - 0.05, D, 0.25, 3.1, d['oakl'], 0.006)
    n = int((L - 0.6) / 0.245)
    for j in range(7):
        for i in range(n): x = 0.45 + 0.245 * i; z = 0.62 + 0.385 * j; b.bar((x + 0.01, D - 0.05, z + 0.03), (x + 0.01, D - 0.16, z + 0.03), 0.004, d['chrome'], 5); [sockp(b, x, D - 0.12 + 0.035 * q, z, col(H_[int(i / n * 10)]), col((0xf5f1e8, H_[(int(i / n * 10) + 4) % 10])[j % 2])) for q in range(2)]
    for x in (1.7, L - 2.0):
        b.lathe((x, 2.4, 0), [(0.3, 0), (0.3, 0.03), (0.03, 0.05), (0.03, 1.7), (0.0005, 1.72)], d['chrome'], 20)
        for r in range(3):
            for q in range(10): a = 2 * math.pi * q / 10 + r * 0.3; b.push((x + 0.27 * math.cos(a), 2.4 + 0.27 * math.sin(a), 0.72 + 0.4 * r), math.degrees(a) + 90); b.bar((0.01, 0.24, 0.03), (0.01, 0.01, 0.03), 0.004, d['chrome'], 4); sockp(b, 0, 0, 0, col(H_[(q + r * 3) % 10]), col(H_[(q + r * 3 + 5) % 10])); b.pop()
    b.box((0.75, 1.0, 0.25), (0.9, 0.7, 0.5), d['wall_m'], 0.02); b.box((0.75, 1.0, 1.0), (0.3, 0.12, 1.0), col(0xff7f51), 0.05); b.box((0.98, 1.0, 0.62), (0.72, 0.13, 0.26), col(0xff7f51), 0.06); b.box((0.75, 0.998, 1.46), (0.33, 0.14, 0.14), col(0xf5f1e8), 0.03); [b.box((0.75, 0.998, 1.2 - 0.2 * i), (0.304, 0.13, 0.07), col(0xf5f1e8), 0.01) for i in range(2)]; counter(P, b, L - 1.35, 4.4, d, 0xff7f51)
    b.lathe((L * 0.52, 4.2, 0), [(0.45, 0), (0.5, 0.42)], d['oakl'], 28, caps=False); b.cyl((L * 0.52, 4.2, 0.3), 0.46, 0.02, d['oakl'], 28); [b.ball((L * 0.52 + 0.4 * math.sqrt(rnd.random()) * math.cos(q * 2.4), 4.2 + 0.4 * math.sqrt(rnd.random()) * math.sin(q * 2.4), 0.4 + rnd.uniform(0, 0.13)), 0.062, col(H_[q % 10]), 9, 6, 0.8) for q in range(46)]


def fill_threads(P, b, L, D, rnd):
    d = m_(); C = [0x18a7a0, 0xf5f1e8, 0x22262e, 0xffc21a, 0xe63946, 0x2b4a8a, 0x8a6a50, 0x9ad0a0]; F = np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]])
    for x0, x1, y in ((0.5, 3.0, D - 0.45), (3.4, L - 0.6, D - 0.45), (1.4, 3.6, 2.9)):
        [(b.bar((x, y, 0), (x, y, 1.6), 0.018, d['cblk'], 8), b.box((x, y, 0.01), (0.05, 0.5, 0.02), d['cblk'], 0.004)) for x in (x0, x1)]; b.bar((x0, y, 1.6), (x1, y, 1.6), 0.018, d['cblk'], 8)
        for i in range(int((x1 - x0 - 0.2) / 0.1)): x = x0 + 0.14 + 0.1 * i; c = col(C[(i // 4 + int(x0 * 3)) % 8]); h = 0.62 + 0.14 * ((i // 4) % 3); b.push((x, y, 1.53), R=rotz(math.radians(90 + rnd.uniform(-7, 7)))); b.pipe([(0, 0, 0.09), (0, 0, 0.02)], 0.003, d['chrome'], 4); b.prism([(-0.2, -0.05), (-0.05, 0), (0.05, 0), (0.2, -0.05), (0.2, -h), (-0.2, -h)], -0.032, 0.032, c, R=F); b.pop()
    b.bz(L - 3.0, L - 1.2, 2.0, 2.9, 0.72, 0.78, d['oakl'], 0.01); [b.bz(x, x + 0.06, y, y + 0.06, 0, 0.72, d['oakl'], 0) for x in (L - 2.95, L - 1.31) for y in (2.05, 2.79)]; [b.box((L - 2.75 + 0.37 * i, 2.25 + 0.38 * j, 0.8 + 0.035 * k), (0.3, 0.3, 0.032), col(C[(i + j * 3 + k // 3) % 8]), 0.01, rz=rnd.uniform(-3, 3)) for i in range(4) for j in range(2) for k in range(3 + (i * 5 + j) % 5)]
    for x, t, l, h in ((0.75, 0xe63946, 0x22262e, 0xffc21a), (1.6, 0x18a7a0, 0x8a6a50, None), (L - 0.9, 0xffc21a, 0x2b4a8a, 0x22262e)): dummy(b, x, 0.95, 0.12, rnd.uniform(-14, 14), col(t), col(l), 1.05, h and col(h))
    [b.box((x, 0.95, 0.06), (w, 0.8, 0.12), d['wall_m'], 0.01) for x, w in ((1.18, 1.8), (L - 0.9, 0.9))]
    for i in range(2): x = 0.06 + 0.0 * i; y0 = 3.7 + 1.0 * i; [b.bz(0.0, 0.95, y_ - 0.02, y_ + 0.02, 0, 2.1, d['wall_m'], 0) for y_ in (y0, y0 + 1.0)]; b.bar((0.95, y0, 2.05), (0.95, y0 + 1.0, 2.05), 0.012, d['cblk'], 7); G = [[(0.95 + 0.03 * math.sin(q * 1.9), y0 + 0.05 + (0.9 if i else 0.55) * q / 14, 2.03 - 1.75 * r / 6) for q in range(15)] for r in range(7)]; b.grid(G, col(0x18a7a0)); b.grid([[(p[0] - 0.006, p[1], p[2]) for p in r[::-1]] for r in G], col(0x18a7a0))
    counter(P, b, L - 1.35, 4.5, d, 0x18a7a0)


def fill_books(P, b, L, D, rnd):
    d = m_()
    def case(x0, x1, y, zs, flip=False):
        b.bz(x0, x1, y + (0.02 if not flip else -0.32), y + (0.3 if not flip else -0.02), 0, 0.1, d['woodd'], 0); [b.bz(x, x + 0.03, y, y + 0.3, 0, zs[-1] + 0.36, d['woodd'], 0.004) for x in (x0 - 0.03, x1)]; b.bz(x0, x1, y + 0.28, y + 0.3, 0.1, zs[-1] + 0.36, d['woodd'], 0)
        for z in zs: b.bz(x0, x1, y, y + 0.28, z - 0.025, z, d['woodd'], 0); books(b, x0 + 0.02, y + 0.15, z, int((x1 - x0 - 0.08) / 0.0375), rnd, 0.27, 0.19, False)
        b.bz(x0 - 0.034, x1 + 0.034, y - 0.01, y + 0.306, zs[-1] + 0.33, zs[-1] + 0.37, d['woodd'], 0.006)
    w = (L - 0.4) / 3; [case(0.2 + w * i + 0.03, 0.2 + w * (i + 1) - 0.03, D - 0.32, [0.12 + 0.36 * q for q in range(8)]) for i in range(3)]; case(1.2, 3.3, 3.2, [0.12, 0.48, 0.84]); case(3.7, 5.2, 3.2, [0.12, 0.48, 0.84])
    b.lathe((L - 1.6, 1.8, 0), [(0.4, 0), (0.4, 0.04), (0.06, 0.08), (0.06, 0.7), (0.62, 0.72), (0.62, 0.77)], d['oakl'], 34)
    for r in range(7): n = 9 - r; [b.box((L - 1.6 + 0.045 * n * math.cos(q * 2 * math.pi / n + r), 1.8 + 0.045 * n * math.sin(q * 2 * math.pi / n + r), 0.79 + 0.045 * r), (0.2, 0.14, 0.04), col((0x6a4c93, 0xffc21a, 0xe63946)[(q + r) % 3]), 0.003, rz=math.degrees(q * 2 * math.pi / n + r)) for q in range(n)]
    b.box((1.0, 1.6, 0.26), (0.9, 0.85, 0.3), col(0x6a4c93), 0.08); b.box((1.0, 1.98, 0.62), (0.9, 0.24, 0.7), col(0x6a4c93), 0.08); [b.box((1.0 + s * 0.44, 1.6, 0.46), (0.18, 0.8, 0.36), col(0x6a4c93), 0.07) for s in (-1, 1)]; b.lathe((1.75, 2.0, 0), [(0.16, 0), (0.15, 0.02), (0.012, 0.04), (0.012, 1.5)], d['cgold'], 18); b.lathe((1.75, 2.0, 1.42), [(0.2, 0), (0.12, 0.26)], d['housel'], 22, caps=False); counter(P, b, L - 1.35, 4.5, d, 0x6a4c93)


def fill_bling(P, b, L, D, rnd):
    d = m_(); g = d['gold2']; gem = [d['gem1'], d['gem2'], d['gem3'], d['glassc']]
    for x, y, w in ((1.3, 1.9, 1.9), (1.3, 3.9, 1.9), (4.0, 1.9, 1.9), (4.0, 3.9, 1.9)):
        b.bz(x - w / 2, x + w / 2, y - 0.3, y + 0.3, 0, 0.78, d['velv'], 0.012); b.bz(x - w / 2 - 0.01, x + w / 2 + 0.01, y - 0.31, y + 0.31, 0.76, 0.8, g, 0.006); b.bz(x - w / 2 + 0.03, x + w / 2 - 0.03, y - 0.27, y + 0.27, 0.8, 0.83, d['velv'], 0); X0, X1, Y0, Y1 = x - w / 2 + 0.005, x + w / 2 - 0.005, y - 0.295, y + 0.295; [b.quad([(*p, 0.8), (*q, 0.8), (*q, 1.1), (*p, 1.1)], d['glassc']) for p, q in (((X0, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1)), ((X1, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0)))]; b.quad([(X0, Y0, 1.1), (X1, Y0, 1.1), (X1, Y1, 1.1), (X0, Y1, 1.1)], d['glassc']); [b.bar((p[0], p[1], 0.8), (p[0], p[1], 1.1), 0.008, g, 6) for p in ((X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1))]; b.pipe([(X0, Y0, 1.1), (X1, Y0, 1.1), (X1, Y1, 1.1), (X0, Y1, 1.1), (X0, Y0, 1.1)], 0.008, g, 6)
        for i in range(9):
            X = x - 0.78 + 0.195 * i; k = i % 3
            if k == 0: b.torus((X, y - 0.05, 0.833), 0.06, 0.007, g, 22, 6); b.ball((X, y - 0.115, 0.842), 0.017, gem[i // 3 % 4], 8, 5)
            elif k == 1: b.cyl((X, y, 0.86), 0.02, 0.06, d['velv'], 10); b.torus((X, y, 0.885), 0.022, 0.006, g, 16, 6); b.ball((X, y - 0.024, 0.9), 0.016, gem[(i // 3 + 1) % 4], 6, 4)
            else: b.box((X, y, 0.85), (0.08, 0.13, 0.03), d['velv'], 0.008); b.cyl((X, y, 0.875), 0.036, 0.014, g, 22); b.cyl((X, y, 0.883), 0.029, 0.004, d['whiteP'], 20); b.box((X, y, 0.868), (0.03, 0.12, 0.008), d['dark'], 0.002)
    b.push((L * 0.5, D - 0.9, 0)); b.lathe((0, 0, 0), [(0.34, 0), (0.34, 0.1), (0.24, 0.16), (0.22, 0.95), (0.32, 1.0), (0.32, 1.05)], d['stoneL'], 28); b.box((0, 0, 1.1), (0.34, 0.34, 0.1), d['velv'], 0.04); b.lathe((0, 0, 1.15), [(0.0005, 0), (0.15, 0.17), (0.11, 0.24), (0.0005, 0.245)], d['gem1'], 9); Q = 0.31; [b.quad([(*p, 1.05), (*q, 1.05), (*q, 1.65), (*p, 1.65)], d['glassc']) for p, q in (((-Q, -Q), (Q, -Q)), ((Q, -Q), (Q, Q)), ((Q, Q), (-Q, Q)), ((-Q, Q), (-Q, -Q)))] if False else b.lathe((0, 0, 1.05), [(0.3, 0), (0.3, 0.42), (0.2, 0.58), (0.0005, 0.64)], d['glassc'], 28, caps=False); b.ball((0, 0, 1.71), 0.03, g, 10, 7); b.pop()
    [b.bz(x - 0.55, x + 0.55, D - 0.1, D, 0.9, 2.5, d['velv'], 0.02) for x in (1.2, L - 1.2)]; [(b.lathe((x - 0.3 + 0.3 * i, D - 0.16, 1.15 + 0.5 * j), [(0.05, 0), (0.09, 0.1), (0.05, 0.22), (0.035, 0.28)], d['cblk'], 14), b.torus((x - 0.3 + 0.3 * i, D - 0.18, 1.33 + 0.5 * j), 0.068, 0.007, g, 18, 6), b.ball((x - 0.3 + 0.3 * i, D - 0.262, 1.3 + 0.5 * j), 0.016, gem[(i + j) % 4], 7, 5)) for x in (1.2, L - 1.2) for i in range(3) for j in range(2)]; [b.bar((x, 5.0, 0.2), (x, 5.0, 0.2001), 0.001, g, 4) for x in ()]; b.pics = [('mal_b1', (0.012, 2.6, 1.95), 1.2, 1.82, 90), ('mal_glow', (L - 0.012, 4.4, 1.95), 1.2, 1.68, -90)]; pot(b, 0.5, 0.75, 0, 1.7, 'snake', 3, g); pot(b, L - 0.5, 0.75, 0, 1.7, 'snake', 5, g)


FILLS = [fill_kicks, fill_tech, fill_glow, fill_fluff, fill_socks, fill_threads, fill_books, fill_bling]


def shop(P, i, rnd):
    """One fitted shop: local x along the front, y into the shop; glass both sides of a wide opening."""
    d = m_(); name, c = SHOPS[i]; left = i < 4; j = i % 4; y0, y1 = SY[j], SY[j + 1]; L, D, H = y1 - y0 - 0.16, 6.9, 3.4; loc = (N0 - 0.1, y0 + 0.08, 0) if left else (N1 + 0.1, y1 - 0.08, 0); rz = 90 if left else -90; W = tf(loc, rz); cm = col(c); b = P.B('shop'); b.at(loc, rz)
    fl = d['oakl'] if i in (0, 3, 6) else d['stoneD2']; b.bz(0, L, 0, D, -0.02, 0.004, fl, 0); b.bz(-0.08, 0, 0, D, 0, 4.3, d['wall_m'], 0); b.bz(L, L + 0.08, 0, D, 0, 4.3, d['wall_m'], 0); b.bz(0, L, D, D + 0.08, 0, 4.3, plain(f'i_back{i}', (0xf5f1e8, 0x22304a, 0xfbe3ec, 0xf4e2c8, 0xf7ede2, 0xe6f2f0, 0xe9e2f2, 0x1c2340)[i], 0.7, bump=0.1), 0); b.bz(0, L, 0.1, D, H, H + 0.04, d['wall_m'], 0)
    a0, a1 = L / 2 - 1.45, L / 2 + 1.45; b.bz(-0.08, L + 0.08, -0.06, 0.1, 2.85, 4.3, cm, 0.012); b.bz(-0.08, L + 0.08, -0.1, -0.06, 2.85, 2.92, d['copper2'], 0.006); b.bz(-0.08, L + 0.08, -0.1, -0.06, 4.16, 4.24, d['copper2'], 0.006)
    for q0, q1 in ((0, a0), (a1, L)): b.bz(q0, q1, -0.03, 0.09, 0, 0.22, d['wall_m'], 0.008); b.quad([(q0, 0.02, 0.22), (q1, 0.02, 0.22), (q1, 0.02, 2.85), (q0, 0.02, 2.85)], d['shopglass']); [b.bz(x - 0.03, x + 0.03, -0.02, 0.07, 0.22, 2.85, d['copper2'], 0.004) for x in (q0 + 0.03, q1 - 0.03)]
    [b.bz(x - 0.1, x + 0.1, -0.1, 0.14, 0, 1.45, d['cblk'], 0.02) for x in (a0 - 0.2, a1 + 0.2)] if i in (0, 1, 7) else None
    [b.bz(x0_, x0_ + 1.1, y_, y_ + 0.3, H - 0.008, H + 0.002, d['panelw'], 0) for x0_ in (0.8, L / 2 - 0.55, L - 1.9) for y_ in (1.5, 3.5, 5.4)]; FILLS[i](P, b, L, D, rnd); tills, tv, pics = getattr(b, 'tills', []), getattr(b, 'tv', []), getattr(b, 'pics', []); b.at(); P.put(b)
    P.text(name, W(L / 2, -0.075, 3.55), 0.62 if len(name) < 11 else 0.52, d['signw'], rz, extrude=0.03); [register(P, W(x, y, 1.02), rz + 180) for x, y in tills]; [P.pic(f'mal_tv{k}', W(*p), w, h, rz, glow_=1.6) for p, w, h, k in tv]; [P.pic(im, W(*p), w, h, rz + r) for im, p, w, h, r in pics]
    for y in (1.8, 4.6): P.light('AREA', W(L / 2, y, H - 0.06), 88, 0xfff0dc, 2.6, aim=W(L / 2, y, 0))
    P.snap('door', W(L / 2, -1.0, 0), rz + 180, note=name.lower()); P.snap('stand', W(L / 2, 0.62, 0), rz + 180, note='inside ' + name.lower())


def upper(P, i, rnd):
    """Window displays along the gallery."""
    d = m_(); left = i < 4; j = i % 4; y0, y1 = SY[j], SY[j + 1]; L = y1 - y0; loc = (N0 - 0.02, y0, UP) if left else (N1 + 0.02, y1, UP); rz = 90 if left else -90; W = tf(loc, rz); nm, c = (('DOG SPA', 0x2b9fe0), ('LAMPS, ONLY', 0xffb84a), ('WIGS & MORE WIGS', 0xe86aa0), ('GUITARS (LOUD)', 0x6a3a1e), ('HATS OFF', 0x3f8f5a), ('JUST PILLOWS', 0x9a86d8), ('PLANT PARENTS', 0x4fae5a), ('CLOCKS. LATE.', 0x2b4a8a))[i]; b = P.B('upshop'); b.at(loc, rz); D = 1.24; H = 3.3
    b.bz(0, L, 0, D, 0, 0.4, d['wall_m'], 0.0); b.bz(0, L, D - 0.03, D, 0.4, H, col(c), 0); [b.bz(*q, 0, D, 0, H, d['wall_m'], 0) for q in ((0, 0.12), (L - 0.12, L))]; b.bz(0, L, 0, D, H - 0.6, H, d['wall_m'], 0); b.quad([(0.12, 0.02, 0.4), (L - 0.12, 0.02, 0.4), (L - 0.12, 0.02, H - 0.6), (0.12, 0.02, H - 0.6)], d['shopglass']); [b.bz(x - 0.03, x + 0.03, -0.02, 0.06, 0.4, H - 0.6, d['copper2'], 0.004) for x in (0.12, L * 0.36, L * 0.64, L - 0.12)]; b.bz(0, L, -0.04, 0, H - 0.6, H - 0.02, col(c), 0.01); [b.bz(0.3 + 1.6 * q, 1.5 + 1.6 * q, 0.3, 0.5, H - 0.612, H - 0.6, d['panelw'], 0) for q in range(4)]
    for k in range(9):
        x = 0.55 + (L - 1.1) * k / 8; y = 0.62; z = 0.4 + (0.24 if k % 2 else 0.0); k % 2 and b.bz(x - 0.26, x + 0.26, y - 0.24, y + 0.24, 0.4, z, d['oakl'], 0.01); h = (0xe63946, 0xffc21a, 0x3fb54a, 0x2b6fc4, 0xe86aa0, 0x7a4fc0, 0x18a7a0, 0xf5f1e8, 0x22262e)[(k * 4 + i) % 9]; m = col(h)
        if i == 0: teddy(b, x, y, z, rnd.uniform(-20, 20), 0.8, (d['fur'], col(0xf5f1e8), col(0x8a6a50))[k % 3], 'blue')
        elif i == 1: b.lathe((x, y, z), [(0.11, 0), (0.1, 0.03), (0.025, 0.06), (0.05, 0.2), (0.02, 0.36), (0.02, 0.44)], m, 18); b.lathe((x, y, z + 0.38), [(0.19, 0), (0.11, 0.24)], d['housel'], 24, caps=False)
        elif i == 2: b.cyl((x, y, z + 0.1), 0.03, 0.2, d['wood'], 10); b.box((x, y, z + 0.33), (0.2, 0.2, 0.26), d['skinm'], 0.05); [b.ball((x + 0.13 * math.cos(q * 0.7), y + 0.02 + 0.12 * math.sin(q * 0.7), z + 0.48 - 0.06 * (q // 9)), 0.07, m, 9, 6) for q in range(27) if not (math.sin(q * 0.7) < -0.4 and q > 8)]; b.ball((x, y, z + 0.52), 0.12, m, 12, 8)
        elif i == 3: b.push((x, y, z + 0.02), R=rotx(-0.16)); [b.cyl((0, 0, 0.18 + q), r, 0.07, m, 24, 'y') for q, r in ((0, 0.17), (0.2, 0.13))]; b.cyl((0, -0.037, 0.24), 0.05, 0.004, d['dark'], 16, 'y'); b.box((0, -0.02, 0.7), (0.05, 0.03, 0.62), d['woodd'], 0.006); b.box((0, -0.02, 1.05), (0.09, 0.03, 0.14), d['woodd'], 0.01); [b.bar((-0.015 + 0.01 * q, -0.042, 0.1), (-0.015 + 0.01 * q, -0.042, 1.05), 0.0015, d['chrome'], 3) for q in range(4)]; b.pop()
        elif i == 4: b.cyl((x, y, z + 0.14), 0.025, 0.28, d['steel'], 10); b.ball((x, y, z + 0.36), 0.12, d['skinm'], 14, 9); b.lathe((x, y, z + 0.4), [(0.26 if k % 3 else 0.17, 0), (0.26 if k % 3 else 0.17, 0.015), (0.135, 0.03), (0.125, 0.2 if k % 3 else 0.08), (0.0005, 0.21 if k % 3 else 0.12)], m, 26); b.lathe((x, y, z + 0.44), [(0.137, 0), (0.135, 0.04)], d['cream'], 26, caps=False)
        elif i == 5: [b.box((x, y, z + 0.08 + 0.15 * q), (0.46, 0.42, 0.15), col((h, 0xf5f1e8, 0xc9a0e8)[q % 3]), 0.06, rz=rnd.uniform(-9, 9)) for q in range(2 + k % 4)]
        elif i == 6: pot(b, x, y, z, 1.1, ('snake', 'fern', 'cactus')[k % 3] if False else 'snake', k, m)
        else: b.box((x, y, z + 0.28), (0.4, 0.14, 0.56), d['woodd'], 0.03) if k % 3 == 0 else None; b.cyl((x, y - 0.08, z + 0.34), 0.17, 0.05, m, 28, 'y'); b.cyl((x, y - 0.108, z + 0.34), 0.145, 0.008, d['paper'], 28, 'y'); b.box((x, y - 0.115, z + 0.38), (0.012, 0.006, 0.09), d['dark'], 0); b.box((x + 0.035, y - 0.115, z + 0.34), (0.08, 0.006, 0.012), d['dark'], 0); k % 3 and b.cyl((x, y, z + 0.09), 0.05, 0.18, d['wood'], 12)
    b.at(); P.put(b); P.text(nm, W(L / 2, -0.055, H - 0.31), 0.36, d['signw'], rz, extrude=0.02); P.light('AREA', W(L / 2, 0.4, H - 0.66), 34, 0xfff0dc, 1.6, aim=W(L / 2, 0.7, 0.4))


def nave(P, rnd):
    d = m_(); b = P.B('floor'); y0, y1 = 0.45, 33.9; b.bz(N0 - 0.1, N1 + 0.1, y0, y1, -0.02, -0.003, d['cblk'], 0); s = 1.0
    for i in range(14):
        for j in range(int(y1 - y0)):
            x, y = N0 + i, 0.5 + j; r = math.hypot(x + 0.5 - CX, (y + 0.5 - 5.0)); b.bz(x + 0.004, x + 0.996, y + 0.004, y + 0.996, -0.01, 0, d['stoneD2'] if i in (0, 13) or (i + j) % 7 == 0 or 2.6 < r < 3.6 else d['stoneL'], 0)
    [b.bz(CX + q * 4.3 - 0.06, CX + q * 4.3 + 0.06, y0 + 0.1, y1 - 0.1, 0, 0.0025, d['copper2'], 0) for q in (-1, 1)]; P.put(b)
    # upper galleries and bridge over the food court
    b = P.B('gallery'); w = d['wall_m']; g = d['copper2']
    for q in (-1, 1): x0, x1 = sorted((CX + q * 7.0, CX + q * 4.3)); b.bz(x0, x1, 5.3, 33.9, 4.32, UP - 0.02, w, 0.0); b.bz(x0, x1, 5.3, 33.9, UP - 0.02, UP, d['stoneD2'], 0); b.bz(*sorted((CX + q * 4.3, CX + q * 4.22)), 5.3, 17.9, 4.24, UP + 0.03, g, 0.01); b.bz(x0, x1, 5.22, 5.3, 4.24, UP + 0.03, g, 0.01)
    b.bz(CX - 4.3, CX + 4.3, 18.0, 33.9, 4.32, UP - 0.02, w, 0); b.bz(CX - 4.3, CX + 4.3, 18.0, 33.9, UP - 0.02, UP, d['stoneL'], 0); b.bz(CX - 4.22, CX + 4.22, 17.92, 18.0, 4.24, UP + 0.03, g, 0.01)
    def rail(p, q, n):
        a, c = np.array(p, float), np.array(q, float); L = np.linalg.norm(c - a); u = (c - a) / L
        for i in range(n): s0, s1 = a + u * (L * i / n + 0.03), a + u * (L * (i + 1) / n - 0.03); b.quad([(*s0, UP + 0.06), (*s1, UP + 0.06), (*s1, UP + 1.02), (*s0, UP + 1.02)], d['shopglass']); [b.bar((*t, UP), (*t, UP + 1.05), 0.013 + 0.0002 * n, d['chrome'], 8) for t in ((a + u * L * i / n), *(((c),) if i == n - 1 else ()))]
        b.pipe([(*a, UP + 1.07), (*c, UP + 1.07)], 0.028, g, 10)
    for q in (-1, 1): X = CX + q * 4.26; rail((X, 5.27), (X, 17.96), 10); rail((CX + q * 6.98, 5.27), (X, 5.27), 2); rail((X, 17.96), (CX + q * 2.42, 17.96), 2); 
    rail((CX - 0.03, 17.96), (CX + 0.03, 17.96), 1); [b.bz(x, x + 0.12, y - 0.6, y + 0.6, 4.312, 4.324, d['panelw'], 0) for x in (CX - 5.9, CX + 5.78) for y in (7.5, 11.0, 14.5, 18.0, 21.5, 25.0, 28.5, 32.0)]; [b.cyl((x, y, 4.316), 0.16, 0.012, d['panelw'], 22) for x in (CX - 2.6, CX, CX + 2.6) for y in (20.0, 23.0, 26.0, 29.0, 32.0)]; [b.cyl((CX + q * 4.5, y, 2.16), 0.2, 4.32, w, 22) for q in (-1, 1) for y in (19.2, 26.4, 33.4)]; [b.torus((CX + q * 4.5, y, z), 0.205, 0.02, g, 24, 6) for q in (-1, 1) for y in (19.2, 26.4, 33.4) for z in (0.12, 4.1)]
    b.bz(N0, N1, 33.9, 34.0, UP - 0.4, 9.7, w, 0); [b.cyl((CX + q * 4.5, y, 0.75 + 0.42 * k), 0.206, 0.2, col((0xe63946, 0xffc21a, 0x18a7a0)[k]), 24) for q in (-1, 1) for y in (19.2, 26.4, 33.4) for k in range(3)]; P.put(b); P.text('MORE STUFF THIS WAY', (CX, 33.88, UP + 2.6), 0.6, d['copper2'], 0, extrude=0.03); P.pic('mal_hours', (CX - 4.9, 33.885, UP + 2.0), 1.25, 1.6, 0, frame=d['copper2'])
    b = P.B('upbits'); [(b.box((x, 32.9, UP + 0.42), (1.7, 0.55, 0.08), d['oakl'], 0.012), [b.box((x + s * 0.7, 32.9, UP + 0.2), (0.08, 0.5, 0.4), d['cblk'], 0.01) for s in (-1, 1)]) for x in (CX - 1.5, CX + 1.5)]; (b.cyl((CX, 30.2, UP + 0.008), 2.5, 0.014, col(0x2b6f95), 56), b.torus((CX, 30.2, UP + 0.012), 2.3, 0.05, d['cream'], 56, 6)); [(b.push((CX + 1.75 * math.cos(a), 30.2 + 1.75 * math.sin(a), UP), math.degrees(a) - 90), b.box((0, 0, 0.24), (1.5, 0.8, 0.36), col(c), 0.08), b.box((0, 0.33, 0.6), (1.5, 0.24, 0.62), col(c), 0.09), [b.box((q * 0.72, 0, 0.42), (0.2, 0.8, 0.4), col(c), 0.07) for q in (-1, 1)], b.pop()) for a, c in ((-0.15, 0xc77a4a), (math.pi + 0.15, 0x3f8f5a), (math.pi / 2, 0xe8b23a))]; b.lathe((CX, 30.2, UP + 0.015), [(0.3, 0), (0.3, 0.03), (0.05, 0.06), (0.05, 0.4), (0.5, 0.42), (0.5, 0.46)], d['oakl'], 32); pot(b, CX, 30.2, UP + 0.475, 0.9, 'snake', 4, d['copper2']); [pot(b, x, y, UP, 2.0, 'snake', i, d['copper2']) for i, (x, y) in enumerate(((CX - 3.6, 18.6), (CX + 3.6, 18.6), (CX + 4.2, 33.2)))]; P.put(b)
    # fountain with three bowls, jets, coins
    b = P.B('fountain'); c = (CX, 5.0); st = d['stoneL']; b.lathe((*c, 0), [(1.5, 0), (1.55, 0.06), (1.42, 0.12), (1.42, 0.42), (1.58, 0.47), (1.58, 0.55), (1.3, 0.55), (1.28, 0.16), (0.0005, 0.15)], st, 48, caps=False); b.torus((*c, 0.55), 1.44, 0.02, g, 48, 6); b.cyl((*c, 0.43), 1.285, 0.01, d['water'], 48); b.lathe((*c, 0.15), [(0.26, 0), (0.14, 0.3), (0.12, 0.7), (0.62, 0.95), (0.66, 1.0), (0.6, 0.99), (0.1, 0.92), (0.08, 1.25), (0.34, 1.42), (0.36, 1.46), (0.3, 1.45), (0.04, 1.4), (0.03, 1.55), (0.0005, 1.58)], g, 36, caps=False); b.cyl((*c, 1.12), 0.58, 0.008, d['water'], 32); b.cyl((*c, 1.585), 0.29, 0.008, d['water'], 24)
    for i in range(12): a = 2 * math.pi * i / 12; ca, sa = math.cos(a), math.sin(a); b.pipe([(c[0] + (0.66 + 0.34 * t) * ca, c[1] + (0.66 + 0.34 * t) * sa, 1.13 + 0.02 * t - 0.72 * t * t) for t in np.linspace(0, 1, 8)], 0.014, d['waterj'], 6); i % 2 == 0 and b.pipe([(c[0] + (0.36 + 0.16 * t) * ca, c[1] + (0.36 + 0.16 * t) * sa, 1.6 - 0.46 * t * t) for t in np.linspace(0, 1, 6)], 0.01, d['waterj'], 6); b.pipe([(c[0] + (1.12 - 0.3 * t) * ca, c[1] + (1.12 - 0.3 * t) * sa, 0.44 + 1.7 * t * (1 - t) * 0.9) for t in np.linspace(0, 1, 9)], 0.011, d['waterj'], 6)
    b.pipe([(c[0], c[1], 1.7), (c[0], c[1], 2.05)], 0.018, d['waterj'], 7); [b.ball((c[0] + rnd.uniform(-0.09, 0.09), c[1] + rnd.uniform(-0.09, 0.09), 2.0 + rnd.uniform(-0.12, 0.12)), 0.016, d['waterj'], 6, 4) for _ in range(12)]; [b.cyl((c[0] + r * math.cos(a), c[1] + r * math.sin(a), 0.17), 0.022, 0.005, d[('gold2', 'copper2', 'chrome')[i % 3]], 10) for i, (r, a) in enumerate([(rnd.uniform(0.4, 1.2), rnd.uniform(0, 6.28)) for _ in range(60)])]; P.put(b); P.snap('stand', (CX + 2.0, 5.0, 0), 90, note='fountain')
    P.light('POINT', (CX, 5.0, 0.75), 6, 0xd8f0ff, 0.3)
    b = P.B('green'); [palm(b, x, y, IN_, h) for x, y, h in ((15.0, 2.4, 4.2), (26.0, 2.4, 4.2), (17.0, 8.3, 3.3), (24.0, 8.3, 3.3)) for IN_ in (d,)]
    for x, y in ((CX - 3.1, 14.2), (CX + 3.1, 14.2)): b.bz(x - 0.42, x + 0.42, y - 1.7, y + 1.7, 0, 0.45, d['stoneD2'], 0.03); b.bz(x - 0.36, x + 0.36, y - 1.64, y + 1.64, 0.43, 0.455, d['soil'], 0); [pot(b, x + rnd.uniform(-0.12, 0.12), y - 1.35 + 0.45 * i, 0.3, 1.35, 'snake', i, d['stoneD2']) for i in range(7)]
    P.put(b)
    for k, (x, y, r) in enumerate(((17.55, 3.1, 60), (23.45, 3.1, -60))): b = P.B('bench'); b.at((x, y, 0), r); b.box((0, 0, 0.44), (1.9, 0.52, 0.07), d['oakl'], 0.014); [b.box((s * 0.72, 0, 0.2), (0.1, 0.46, 0.4), d['cblk'], 0.012) for s in (-1, 1)]; b.at(); P.put(b); P.snap('sit', (x, y, 0.475), r, 0.475, 'both', note='nave bench')
    # map totem
    b = P.B('map'); b.at((16.6, 5.6, 0), 28); b.box((0, 0, 1.15), (1.2, 0.18, 2.3), d['cnavy'], 0.03); b.box((0, 0, 2.32), (1.24, 0.22, 0.06), d['copper2'], 0.01); b.box((0, 0, 0.06), (1.4, 0.5, 0.12), d['stoneD2'], 0.02); b.at(); P.put(b); P.pic('mal_map', tf((16.6, 5.6, 0), 28)(0, -0.096, 1.32), 1.05, 1.5, 28, glow_=0.85); P.snap('stand', tf((16.6, 5.6, 0), 28)(0, -1.15, 0), 208, note='mall map')
    # pretzel cart
    b = P.B('pretzel'); X, Y = 24.6, 11.0; b.at((X, Y, 0), -90); b.box((0, 0, 0.55), (1.7, 0.8, 0.9), col(0x5a2a1a), 0.03); b.box((0, 0, 1.02), (1.8, 0.9, 0.05), d['oakl'], 0.01); [b.cyl((s * 0.65, -0.42, 0.26), 0.26, 0.06, d['cgold'], 26, 'y') for s in (-1, 1)]; [b.bar((s * 0.82, q * 0.38, 1.04), (s * 0.82, q * 0.38, 2.3), 0.022, d['cgold'], 8) for s in (-1, 1) for q in (-1, 1)]; [b.box((-0.86 + 0.173 * i + 0.0865, 0, 2.38), (0.17, 1.1, 0.14), d[('stripeR', 'stripeW')[i % 2]], 0.02) for i in range(10)]; b.bz(-0.6, 0.6, -0.3, 0.3, 1.05, 1.08, d['steel'], 0); [b.quad([(p[0], p[1], 1.05), (q[0], q[1], 1.05), (q[0], q[1], 1.62), (p[0], p[1], 1.62)], d['glassc']) for p, q in (((-0.65, -0.34), (0.65, -0.34)), ((0.65, -0.34), (0.65, 0.34)), ((-0.65, 0.34), (-0.65, -0.34)))]; b.box((0, 0, 1.63), (1.34, 0.72, 0.03), d['cgold'], 0.006); b.bar((-0.55, 0, 1.45), (0.55, 0, 1.45), 0.01, d['chrome'], 6)
    ga = d['cookie'] if 'cookie' in d else col(0xc47a30)
    for i in range(6): x = -0.45 + 0.18 * i; T = np.linspace(-0.35, math.pi * 2 + 0.35 - math.pi * 0, 22); b.pipe([(x + 0.075 * math.cos(t) * (1 if True else 0), -0.012 * math.cos(t * 2), 1.36 + 0.07 * math.sin(t)) for t in np.linspace(-1.1, math.pi + 1.1, 14)] , 0.016, ga, 7); b.pipe([(x + 0.035, -0.02, 1.30), (x - 0.045, -0.018, 1.37), (x - 0.06, -0.012, 1.41)], 0.014, ga, 7); b.pipe([(x - 0.035, -0.014, 1.30), (x + 0.045, -0.03, 1.37), (x + 0.06, -0.012, 1.41)], 0.014, ga, 7)
    [b.ball((rnd.uniform(-0.5, 0.5), rnd.uniform(-0.22, 0.22), 1.1), 0.05, ga, 9, 6, 0.6) for _ in range(20)]; b.at(); P.put(b); P.pic('mal_pret', tf((X, Y, 0), -90)(0, -0.406, 0.62), 1.4, 0.35, -90); P.light('AREA', (X, Y, 1.6), 10, 0xffc880, 0.8, aim=(X, Y, 1.0)); P.snap('stand', (X - 1.3, Y, 0), 90, note='pretzel cart')
    # coin ride: a small rocket
    b = P.B('ride'); X, Y = 15.6, 12.4; b.at((X, Y, 0), 60); b.box((0, 0, 0.16), (0.9, 1.5, 0.32), d['cnavy'], 0.04); b.cyl((0, 0, 0.42), 0.1, 0.24, d['chrome'], 14); r_ = col(0xe63946); b.smooth_lathe((0, 0.62, 0.86), [(0.001, 0), (0.2, 0.02), (0.31, 0.3), (0.3, 0.8), (0.17, 1.25), (0.001, 1.45)], r_, 26, R=rotx(math.radians(90 + 6))); b.box((0, 0.1, 1.08), (0.34, 0.6, 0.16), d['cblk'], 0.03); b.box((0, 0.38, 1.28), (0.34, 0.1, 0.36), d['yellow'], 0.03); [b.box((s * 0.33, 0.45, 0.84), (0.32, 0.4, 0.05), d['yellow'], 0.016, R=roty(s * 0.3)) for s in (-1, 1)]; b.box((0, 0.52, 1.24), (0.05, 0.36, 0.34), d['yellow'], 0.016); b.torus((0, -0.24, 1.2), 0.1, 0.014, d['chrome'], 18, 6); [b.cyl((s * 0.29, -0.25, 0.92), 0.075, 0.03, d['whiteP'], 18, 'x') for s in (-1, 1)]; b.box((0.62, -0.55, 0.5), (0.24, 0.2, 1.0), d['yellow'], 0.03); b.box((0.62, -0.655, 0.72), (0.1, 0.012, 0.14), d['steel'], 0.004); b.at(); P.put(b); P.pic('mal_ride', tf((X, Y, 0), 60)(0, -0.756, 0.17), 0.62, 0.25, 60); P.snap('sit', tf((X, Y, 0), 60)(0, 0.1, 1.16), 60, 1.16, 'bix', note='rocket ride')
    # security desk, bins, wet sign, banners
    b = P.B('security'); X, Y = 25.6, 6.6; b.at((X, Y, 0), -60); b.box((0, 0, 0.52), (1.5, 0.6, 1.04), d['cnavy'], 0.03); b.box((0, 0, 1.06), (1.6, 0.7, 0.05), d['copper2'], 0.01); b.lathe((0.5, 0, 1.08), [(0.05, 0), (0.05, 0.02), (0.012, 0.03), (0.012, 0.3)], d['cblk'], 12); mug(b, -0.5, 0.05, 1.085); donut(b, -0.3, 0.05, 1.085) if False else b.torus((-0.28, 0.02, 1.105), 0.045, 0.024, d['pinkx'] if 'pinkx' in d else d['red'], 18, 8); b.at(); P.put(b); P.text('SECURITY (NAPPING)', tf((X, Y, 0), -60)(0, -0.306, 0.68), 0.11, d['copper2'], -60, extrude=0.004); screen(P, b := P.B('secpc'), (*tf((X, Y, 0), -60)(0.1, 0.12, 1.085),), 120, 'mal_tv2', 0.4, 0.26); P.put(b); P.snap('stand', tf((X, Y, 0), -60)(0, 0.95, 0), -60, note='security desk', who='bix')
    b = P.B('bins'); [bin_(b, x, y, 0, 0.22, 0.85, d['copper2'], seed=i) for i, (x, y) in enumerate(((15.6, 7.6), (25.3, 15.4), (16.4, 20.2), (27.1, 33.35)))]; P.put(b); wet_sign(P, (22.9, 6.2, 0), 25)
    for i, y in enumerate((6.8, 11.0, 15.2)): [P.pic(f'mal_b{i + 1}', (CX, y + s * 0.012, 7.9), 2.0, 3.04, 0 if s < 0 else 180) for s in (-1, 1)]; b = P.B('banner'); b.bar((CX - 1.1, y, 9.45), (CX + 1.1, y, 9.45), 0.025, d['copper2'], 8); [b.bar((CX + s * 0.9, y, 9.45), (CX + s * 0.9, y, 12.4), 0.006, d['cblk'], 5) for s in (-1, 1)]; P.put(b)
    for y in (3.5, 9.5, 15.5): P.light('AREA', (CX, y, 11.4), 420, 0xfff2e0, 6.0, aim=(CX, y, 0)).visible_camera = False
    P.light('AREA', (CX, 26, 10.4), 420, 0xfff2e0, 7.0, aim=(CX, 26, UP)).visible_camera = False; [P.light('AREA', (x, y, 4.28), 40, 0xfff0dc, 1.6, aim=(x, y, 0)) for x in (CX - 5.85, CX + 5.85) for y in (8.5, 15.0)]


def court(P, rnd):
    """Food court under the bridge: three counters with kitchens behind, tables, trays."""
    d = m_(); Y = 33.9; b = P.B('court'); w_ = 14.0 / 3; KD = 37.55
    b.bz(N0, N1, Y, KD, -0.02, 0, d['stoneD2'], 0); b.bz(N0, N1, KD - 0.04, KD, 0, 4.3, d['tile'] if 'tile' in d else d['whiteP'], 0); [b.bz(x - 0.06, x + 0.06, Y + 0.02, KD - 0.04, 0, 4.3, d['wall_m'], 0) for x in (N0 + 0.06, N0 + w_, N0 + 2 * w_, N1 - 0.06)]; b.bz(N0, N1, Y, KD, 3.3, 3.34, d['whiteP'], 0)
    for i, (c, c2) in enumerate(((0x8a1c1c, 0xffd23f), (0x12403a, 0xffa94d), (0x24602e, 0xe8f7b0))):
        x0, x1 = N0 + w_ * i + 0.06, N0 + w_ * (i + 1) - 0.06; xm = (x0 + x1) / 2; cm = col(c); b.bz(x0, x1 - 0.9, Y - 0.1, Y + 0.55, 0, 1.0, cm, 0.012); b.bz(x0, x1 - 0.86, Y - 0.16, Y + 0.6, 1.0, 1.05, d['stoneL'], 0.012); [b.box((x0 + 0.24 + 0.4 * k, Y - 0.112, 0.55), (0.32, 0.02, 0.6), col(c2), 0.008) for k in range(9)]; b.bar((x0 + 0.05, Y - 0.36, 0.86), (x1 - 0.95, Y - 0.36, 0.86), 0.02, d['chrome'], 8); b.bar((x0 + 0.05, Y - 0.24, 0.86), (x1 - 0.95, Y - 0.24, 0.86), 0.02, d['chrome'], 8); [b.bar((x0 + 0.3 + 1.0 * k, Y - 0.1, 0.8), (x0 + 0.3 + 1.0 * k, Y - 0.37, 0.84), 0.014, d['chrome'], 6) for k in range(4)]
        b.bz(x0, x1, Y - 0.1, Y + 0.1, 2.3, 4.3, cm, 0.01); b.bz(x0, x1, Y - 0.14, Y - 0.1, 2.3, 2.38, d['copper2'], 0.006); P.pic(f'mal_f{i + 1}', (xm, Y - 0.115, 3.2), 3.3, 1.54, 0, glow_=0.95); register(P, (x0 + 0.65, Y + 0.12, 1.05), 180)
        # trays, cups, kitchen line
        for k in range(6): b.box((x1 - 1.35, Y + 0.2, 1.06 + 0.018 * k), (0.44, 0.32, 0.014), d['tray'], 0.006)
        [CI.cup(b, x0 + 1.3 + 0.13 * k, Y + 0.3, 1.05, 1.0, ('stripeR', 'cnavy2')[k % 2], False) for k in range(3)]; b.bz(x0 + 0.1, x1 - 0.1, KD - 0.75, KD - 0.06, 0, 0.9, d['steel'], 0.01); b.bz(x0 + 0.05, x1 - 0.05, KD - 0.8, KD - 0.05, 0.9, 0.94, d['steel'], 0.008); b.bz(x0 + 0.2, x1 - 0.2, KD - 0.4, KD - 0.06, 1.62, 1.65, d['steel'], 0.004); [b.lathe((x0 + 0.45 + 0.42 * k, KD - 0.22, 1.65), [(0.13, 0), (0.14, 0.16)], d[('steel', 'chrome')[k % 2]], 18) for k in range(9)]
        if i == 0: b.bz(x0 + 0.5, x0 + 2.0, KD - 0.72, KD - 0.12, 0.94, 0.98, d['cblk'], 0); [b.cyl((x0 + 0.7 + 0.24 * (k % 6), KD - 0.56 + 0.24 * (k // 6), 0.992), 0.08, 0.02, d['cola'], 16) for k in range(12)]; [b.lathe((x0 + 2.4 + 0.24 * (k % 5), KD - 0.55 + 0.2 * (k // 5), 0.94), [(0.0005, 0), (0.08, 0.005), (0.085, 0.03), (0.05, 0.075), (0.0005, 0.085)], ga_(d), 14) for k in range(10)]
        if i == 1: [(b.smooth_lathe((x0 + 0.9 + 0.95 * k, KD - 0.42, 0.95), [(0.001, 0), (0.12, 0.03), (0.26, 0.15), (0.27, 0.16), (0.25, 0.15), (0.11, 0.05), (0.001, 0.03)], d['cblk'], 24), [b.torus((x0 + 0.9 + 0.95 * k + rnd.uniform(-0.07, 0.07), KD - 0.42 + rnd.uniform(-0.07, 0.07), 1.0 + 0.012 * q), rnd.uniform(0.04, 0.09), 0.009, d['pop2'], 14, 5) for q in range(9)]) for k in range(3)]; [b.box((x0 + 1.9 + 0.17 * (k % 4), Y + 0.32, 1.12), (0.11, 0.1, 0.13), d['whiteP'], 0.012) for k in range(4)]
        if i == 2: [(b.box((x0 + 0.65 + 0.62 * k, KD - 0.42, 0.965), (0.54, 0.4, 0.05), d['steel'], 0.006), [b.ball((x0 + 0.65 + 0.62 * k + rnd.uniform(-0.2, 0.2), KD - 0.42 + rnd.uniform(-0.13, 0.13), 1.0), 0.05, d[('leaf' if 'leaf' in d else 'green', 'red', 'mustard', 'leaf' if 'leaf' in d else 'green', 'whiteP')[k]], 8, 5, 0.7) for _ in range(20)]) for k in range(5)]
        P.light('AREA', (xm, KD - 1.6, 3.28), 60, 0xfff2e4, 1.8, aim=(xm, KD - 1.6, 0)); P.snap('stand', (x0 + 1.7, Y - 1.1, 0), 180, note=('burger barn', 'wok this way', 'salad')[i]); P.snap('stand', (x0 + 1.7, Y + 1.35, 0), 0, note='behind the counter', who='bix')
    P.put(b)
    # tables with trays; a reinforced chair for the big one
    b = P.B('tables'); T = [(15.4, 22.0), (15.4, 25.2), (15.4, 28.6), (18.9, 21.4), (22.1, 21.4), (18.7, 25.0), (22.3, 25.0), (18.7, 28.6), (22.3, 28.6), (25.7, 22.0), (25.7, 25.2)]
    for i, (x, y) in enumerate(T):
        rtable(P, b, x, y, 0, 0.44, 0.74, cloth=False)
        for q, r in enumerate(((0, 180) if x in (15.4, 25.7) else (90, -90))):
            if i == 5 and q == 0: continue
            p = tf((x, y, 0), r)(0, 0.72 + 0.04 * ((i + q) % 3), 0); chair(P, p, r + rnd.uniform(-7, 7), 'chrome' if i % 2 else 'cblk', ('red', 'teal', 'mustard')[i % 3])
        if i in (0, 2, 5, 7, 9):
            z = 0.74; b.box((x, y - 0.02, z + 0.008), (0.44, 0.32, 0.014), d['tray'], 0.006, rz=7 * i); CI.cup(b, x + 0.13, y + 0.06, z + 0.016, 0.95, 'stripeR'); b.lathe((x - 0.08, y - 0.02, z + 0.016), [(0.0005, 0), (0.05, 0.004), (0.052, 0.03), (0.053, 0.04), (0.04, 0.062), (0.0005, 0.072)], ga_(d), 16); b.cyl((x - 0.08, y - 0.02, z + 0.05), 0.057, 0.012, d['leaf' if 'leaf' in d else 'green'], 14); [b.box((x + 0.06 + rnd.uniform(-0.03, 0.03), y - 0.1 + rnd.uniform(-0.02, 0.02), z + 0.024 + 0.006 * (k % 3)), (0.011, 0.07, 0.011), d['pop2'], 0.002, rz=rnd.uniform(0, 180)) for k in range(12)]; (x, y) != (18.7, 25.0) and P.snap('sit', tf((x, y, 0), 0 if x in (15.4, 25.7) else 90)(0, 0.72, 0.46), 0 if x in (15.4, 25.7) else 90, 0.46, 'bix', note='food court')
        else: napkins(b, x, y + 0.05, 0.74)
    [pendant(P, b, x, y, 4.31, 1.55, d['copper2'], 0.26, 26, 0xffd9a8) for x, y in ((18.9, 21.4), (22.1, 21.4), (18.7, 25.0), (22.3, 25.0), (18.7, 28.6), (22.3, 28.6))]; P.put(b); bigchair(P, (18.7 - 1.38, 25.0, 0), 90)
    b = P.B('trayreturn'); X, Y_ = 27.1, 32.2; b.at((X, Y_, 0), -90); b.box((0, 0, 0.6), (1.2, 0.55, 1.2), d['wall_m'], 0.02); b.box((0, -0.28, 0.82), (0.5, 0.02, 0.22), d['cblk'], 0.01); b.box((0, 0, 1.22), (1.26, 0.6, 0.04), d['oakl'], 0.008); [b.box((-0.3, 0, 1.25 + 0.02 * k), (0.44, 0.32, 0.014), d['tray'], 0.006, rz=rnd.uniform(-5, 5)) for k in range(9)]; b.at(); P.put(b); P.text('THANKS, I GUESS', tf((X, Y_, 0), -90)(0, -0.282, 1.02), 0.09, d['copper2'], -90, extrude=0.003)
    for x in (17.2, CX, 23.8):
        for y in (21.5, 27.0, 31.6): P.light('AREA', (x, y, 4.28), 62, 0xffeedb, 1.8, aim=(x, y, 0))


ga_ = lambda d: plain('i_bunb', 0xd9964a, 0.45, coat=0.2, vary=0.1)


def build(org):
    P = Place('mall', org); rnd = random.Random(23); m_(); nave(P, rnd); escalators(P); [shop(P, i, rnd) for i in range(8)]; [upper(P, i, rnd) for i in range(8)]; court(P, rnd); return P
