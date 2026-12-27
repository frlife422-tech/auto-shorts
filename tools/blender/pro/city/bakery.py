"""Sweet Crumbs: chilled cake case, bread wall, espresso bar and bistro tables in front; deck oven, decorating table and mixer in the open kitchen behind."""
from .props import *
from .food import *

VIEWS = {'street': ((7.6, -10.0, 1.9), (4.4, 0, 2.6), 22, 16 / 9), 'front': ((7.3, 2.35, 1.95), (3.0, 7.4, 1.15), 17, 16 / 9), 'case': ((5.0, 4.3, 1.6), (1.9, 6.0, 0.95), 18, 16 / 9), 'kitchen': ((1.05, 8.05, 2.0), (7.0, 11.6, 0.95), 16, 16 / 9), 'tables': ((7.9, 5.0, 1.95), (1.2, 1.7, 0.8), 17, 16 / 9), 'duo': ((6.6, 1.75, 1.45), (4.4, 4.75, 1.25), 13.5, 9 / 16)}
DUO = [('brutus', 'Idle_Talking_Loop', 20, (3.95, 4.5, 0), 36, 'happy', (0, 0)), ('bix', 'Idle_Talking_Loop', 46, (5.65, 4.25, 0), 14, 'scheming', (-0.2, 0.2))]
FILL, EXP, GLOW = {'day': 1.3, 'night': 0.5}, {'day': 0.1, 'night': -0.5}, 0.6
OUT = {'day': 4.2}
X0, X1, Y0, Y1, H = 0.32, 8.68, 0.32, 12.62, 3.7
CY0, CY1, CT = 5.2, 6.0, 1.0                                                     # counter line: front, back, height of the till counter


def m_():
    d = mats()
    if 'bblue' not in d: d.update(bblue=plain('i_bkblue', 0xa9d5ee, 0.55, bump=0.12), bblued=plain('i_bkblued', 0x5b9cc4, 0.42, coat=0.2), bcream=plain('i_bkcream', 0xfdf1dc, 0.6, bump=0.12), subway=pbr('i_bksub', 'long_white_tiles', 0.75, tint=0xfbf6ea, grey=True, dirt=0.05, rough=0.45), oak=pbr('i_bkoak2', 'laminate_floor_02', 0.5, tint=0xecc797, grey=True, dirt=0.04, dirt_h=0, rough=0.9), marblb=pbr('i_bkmarb', 'marble_01', 0.5, tint=0xf6f3ee, grey=True, dirt=0, rough=0.35), wick=plain('i_bkwick', 0xb98348, 0.85, bump=0.9, bscale=110), linen=plain('i_bklinen', 0xf3ead8, 0.95, bump=0.5, bscale=160), rosep=plain('i_bkrose', 0xf08fb0, 0.4, coat=0.2), ember=glow('i_bkember', 0xff8a2a, 7, 7), strip=glow('i_bkstrip', 0xfff0d4, 9, 9, body=(1, 0.98, 0.94)), beans=plain('i_bkbeans', 0x3a2013, 0.4, coat=0.3, bump=1.0, bscale=60))
    return d


def tag(P, k, loc, rz=0.0, w=0.085, wall=None, rx=78): u, v = (k % 4) / 4, 1 - (k // 4 + 1) / 4; return P.pic('bak_tags', loc, w, w * 0.625, rz, wall, rx=rx, uv=(u, v, u + 0.25, v + 0.25), rough=0.6)


def basket(b, x, y, z, w, l, h=0.1, rz=0.0, tilt=0.0):
    """Wicker basket with a linen lining; bread is laid into it by the caller (same frame)."""
    d = m_(); b.push((x, y, z), R=rotz(math.radians(rz)) @ rotx(math.radians(tilt))); b.box((0, 0, 0.01), (w, l, 0.02), d['wick'], 0.004)
    for i in range(4): zz = 0.02 + (h - 0.02) * (i + 0.5) / 4; e = 0.006 * i; [b.box((s * (w / 2 + e), 0, zz), (0.022, l + 2 * e, (h - 0.02) / 4 * 0.96), d['wick'], 0.006) for s in (-1, 1)]; [b.box((0, s * (l / 2 + e), zz), (w + 2 * e, 0.022, (h - 0.02) / 4 * 0.96), d['wick'], 0.006) for s in (-1, 1)]
    b.box((0, 0, 0.026), (w - 0.03, l - 0.03, 0.012), d['linen'], 0.003); [b.box((0, s * (l / 2 - 0.016), h * 0.62), (w - 0.02, 0.012, h * 0.8), d['linen'], 0.003) for s in (-1, 1)]


def case(P, x0, x1, rnd):
    """Chilled display case: oak plinth, curved glass, three lit shelves, sliding doors on the staff side."""
    d = m_(); f = fm(); w = x1 - x0; cx = (x0 + x1) / 2; zb, zt = 0.44, 1.32; b = P.B('case'); b.bz(x0, x1, CY0 + 0.06, CY1, 0, 0.09, d['dark'], 0); b.bz(x0, x1, CY0, CY1, 0.09, zb, d['bcream'], 0.012); n = int(w / 0.13); [b.box((x0 + w * (i + 0.5) / n, CY0 - 0.004, 0.27), (w / n - 0.012, 0.022, 0.29), d['bblue'], 0.007) for i in range(n)]; b.bz(x0 - 0.01, x1 + 0.01, CY0 - 0.02, CY1, zb - 0.02, zb + 0.02, d['oak'], 0.006)
    b.bz(x0 - 0.02, x1 + 0.02, CY0 + 0.14, CY1 + 0.02, zt, zt + 0.045, d['marblb'], 0.012); [b.box((x, (CY0 + CY1) / 2 + 0.06, (zb + zt) / 2 + 0.01), (0.03, 0.66, zt - zb - 0.02), d['chrome'], 0.004) for x in (x0 + 0.015, x1 - 0.015)]; b.bar((x0, CY0 + 0.15, zt - 0.012), (x1, CY0 + 0.15, zt - 0.012), 0.013, d['chrome'], 10)
    prof = [(CY0 + 0.01, zb + 0.02), (CY0 + 0.012, 0.8), (CY0 + 0.03, 1.02), (CY0 + 0.075, 1.2), (CY0 + 0.15, zt - 0.012)]; [b.quad([(x0 + 0.03, ya, za), (x1 - 0.03, ya, za), (x1 - 0.03, yb, zb_), (x0 + 0.03, yb, zb_)], d['glassc']) for (ya, za), (yb, zb_) in zip(prof[:-1], prof[1:])]
    Z = (zb + 0.022, 0.755, 1.03); Y = ((CY0 + 0.06, CY1 - 0.06), (CY0 + 0.15, CY1 - 0.06), (CY0 + 0.24, CY1 - 0.06))
    for k, z in enumerate(Z):
        if k: b.bz(x0 + 0.03, x1 - 0.03, Y[k][0], Y[k][1], z - 0.012, z, d['glassc'], 0); b.bar((x0 + 0.03, Y[k][0], z - 0.006), (x1 - 0.03, Y[k][0], z - 0.006), 0.008, d['chrome'], 8); b.bar((x0 + 0.04, Y[k][0] + 0.03, z - 0.022), (x1 - 0.04, Y[k][0] + 0.03, z - 0.022), 0.007, d['strip'], 6)
        else: b.bz(x0 + 0.03, x1 - 0.03, CY0 + 0.03, CY1 - 0.05, z - 0.004, z, d['marblb'], 0)
    b.bar((x0 + 0.04, CY0 + 0.2, zt - 0.02), (x1 - 0.04, CY0 + 0.2, zt - 0.02), 0.009, d['strip'], 6); b.box((x1 - 0.3, CY0 - 0.016, 0.2), (0.3, 0.012, 0.12), d['dark'], 0.004); [b.box((x1 - 0.3, CY0 - 0.024, 0.155 + 0.02 * i), (0.27, 0.008, 0.007), d['steel'], 0) for i in range(5)]; P.put(b)
    for i in range(3): P.light('AREA', (x0 + w * (i + 0.5) / 3, CY0 + 0.25, zt - 0.03), 7, 0xfff1da, 0.6, aim=(x0 + w * (i + 0.5) / 3, CY0 + 0.4, 0.4))
    hw = w / 2 - 0.03
    for i in range(2):
        gh = zt - zb - 0.12; q = P.B('slide'); q.box((0, 0, 0), (hw, 0.008, gh), d['glassc'], 0); [q.box((s * (hw / 2 - 0.012), 0, 0), (0.024, 0.014, gh), d['chrome'], 0.003) for s in (-1, 1)]; q.box(((1 - 2 * i) * -(hw / 2 - 0.05), 0.008, 0), (0.02, 0.01, 0.16), d['dark'], 0.003); P.joint(q, (x0 + 0.05 + (hw - 0.02) * (i + 0.5), CY1 - 0.046 + 0.026 * i, (zb + zt) / 2 + 0.006), 0, 'slidex', (hw - 0.1) * (1 - 2 * i), 0, name=f'case_{i + 1}')
    # --- goods: whole cakes below, tarts and slices in the middle, small things on top
    C = [dict(ice='pink', drip='choc', body='sponge', fill='cream', top='berry', cut=55), dict(ice='cream', body='velvet', fill='cream', top='straw', cut=70), dict(ice='choc', body='cocoa', fill='choc', top='choc', drip=None), dict(ice='lemon', drip='cream', body='sponge', fill='lemon', top='lemon', cut=48), dict(ice='blue', body='cocoa', fill='cream', top='sprinkle', ros=10), dict(ice='cream', body='carrot', fill='cream', top='blueb', cut=80, coat=False, layers=4), dict(ice='mint', drip='choc', body='cocoa', fill='mint', top='berry', cut=60)]; TG = (3, 7, 1, 6, 8, 9, 5); n = 7; b = P.B('cakes')
    for i in range(n): x = x0 + 0.05 + (w - 0.1) * (i + 0.5) / n; cake(b, x, CY0 + 0.42, Z[0], 0.17, (0.13, 0.15, 0.11, 0.13, 0.12, 0.15, 0.13)[i], seed=i, rz=(-14, 10, 0, 12, 0, -8, 16)[i], **C[i]); tag(P, (15, 7, 1, 6, 0, 9, 5)[i] if i not in (0, 4) else (3, 8)[i // 4], (x, CY0 + 0.115, Z[0] + 0.032), 0, 0.1)
    P.put(b); b = P.B('slices'); nx = 6
    for i in range(nx):
        x = x0 + 0.05 + (w - 0.1) * (i + 0.5) / nx; k = (2, 7, 4, 9, 2, 1)[i]; b.box((x, (Y[1][0] + Y[1][1]) / 2 + 0.03, Z[1] + 0.006), (w / nx - 0.06, 0.48, 0.01), d['whiteP'], 0.003); z = Z[1] + 0.011
        for u in range(4):
            for v in range(3):
                X, YY = x - (w / nx - 0.18) / 2 + (w / nx - 0.18) * u / 3, Y[1][0] + 0.13 + 0.16 * v
                if (i, u, v) in ((0, 1, 0), (1, 2, 0), (2, 3, 0), (3, 0, 0), (5, 2, 1)): continue                  # sold
                if i in (0, 4): tart(b, X, YY, z, 0.055, ('berry', 'lemon')[i // 4] if i == 0 else 'lemon', seed=u + v)
                elif i in (1, 3, 5): (u < 3) and cakeslice(b, X + 0.03, YY + 0.01, z, 0.12, 0.09, ('velvet', 'carrot', 'cocoa')[i // 2], ('cream', 'cream', 'choc')[i // 2], ('cream', 'cream', 'pink')[i // 2], top=('berry', 'blueb', 'berry')[i // 2], rz=8)
                else: eclair(b, X, YY - 0.02, z, ('choc', 'pink', 'choc', 'mint')[u], 90)
        tag(P, k, (x, Y[1][0] + 0.02, Z[1] + 0.03), 0, 0.09)
    P.put(b); b = P.B('smalls')
    for i in range(nx):
        x = x0 + 0.05 + (w - 0.1) * (i + 0.5) / nx; k = (3, 5, 8, 3, 0, 5)[i]; ww = w / nx - 0.07; b.box((x, Y[2][0] + 0.25, Z[2] + 0.006), (ww, 0.42, 0.01), d['whiteP'] if i % 2 else d['oak'], 0.003); z = Z[2] + 0.011
        if i in (1, 5): [macaron(b, x - ww / 2 + 0.06 + (ww - 0.12) * u / 6, Y[2][0] + 0.1 + 0.062 * v, z + 0.03 * h, ('pink', 'mint', 'lemon', 'blue', 'lila', 'choc', 'cream')[(u + i) % 7]) for u in range(7) for v in range(5) for h in range(2) if h == 0 or (u + v) % 2 == 0]
        elif i == 4: [croissant(b, x - ww / 2 + 0.1 + (ww - 0.2) * u / 2, Y[2][0] + 0.12 + 0.13 * v, z, 1.05, rz=12 * (u - 1)) for u in range(3) for v in range(3) if (u, v) != (2, 0)]
        elif i == 2: [donut(b, x - ww / 2 + 0.07 + (ww - 0.14) * u / 3, Y[2][0] + 0.1 + 0.135 * v, z, ('pink', 'choc', 'blue', 'cream')[(u + v) % 4], seed=u + 4 * v) for u in range(4) for v in range(3)]
        else: [cupcake(b, x - ww / 2 + 0.06 + (ww - 0.12) * u / 3, Y[2][0] + 0.09 + 0.125 * v, z, (('pink', 'cream', 'mint', 'choc'), ('blue', 'lemon', 'lila', 'pink'))[i // 3][(u + v) % 4], top=('berry', 'sprinkle')[(u + v) % 2], seed=u + 5 * v, s=1.1) for u in range(4) for v in range(3) if (i, u, v) not in ((0, 3, 0), (3, 1, 0))]
        tag(P, k, (x, Y[2][0] + 0.012, Z[2] + 0.03), 0, 0.085)
    P.put(b); return zt + 0.045


def espresso(P, loc, rz):
    """Two-group machine, its working side towards -y before rz; cups warm on top."""
    d = m_(); b = P.B('espresso'); b.at(loc, rz); s, c = d['steel'], d['chrome']; b.box((0, 0.02, 0.05), (0.78, 0.5, 0.06), d['dark'], 0.012); b.box((0, 0.12, 0.3), (0.78, 0.3, 0.44), d['bblued'], 0.03); b.box((0, -0.04, 0.45), (0.76, 0.3, 0.15), c, 0.03); b.box((0, -0.14, 0.085), (0.7, 0.24, 0.02), s, 0.004); [b.box((-0.33 + 0.03 * i, -0.14, 0.098), (0.012, 0.22, 0.006), d['dark'], 0) for i in range(23)]; b.box((0, 0.04, 0.54), (0.76, 0.42, 0.02), s, 0.006); b.pipe([(-0.36, -0.15, 0.55), (-0.36, -0.15, 0.6), (0.36, -0.15, 0.6), (0.36, -0.15, 0.55)], 0.007, c, 8)
    b.box((0, 0.275, 0.32), (0.6, 0.012, 0.16), d['bcream'], 0.004); [b.box((sx * 0.34, 0.1, 0.02), (0.06, 0.06, 0.04), d['dark'], 0.01) for sx in (-1, 1)]
    for x in (-0.18, 0.18):
        b.cyl((x, -0.1, 0.365), 0.045, 0.05, c, 20); b.cyl((x, -0.1, 0.33), 0.04, 0.03, c, 20); b.bar((x, -0.13, 0.33), (x, -0.3, 0.315), 0.014, d['woodd'], 10); b.ball((x, -0.3, 0.315), 0.017, d['woodd'], 10, 6); [b.bar((x + 0.014 * q, -0.1, 0.32), (x + 0.02 * q, -0.1, 0.285), 0.006, c, 6) for q in (-1, 1)]; [b.cyl((x - 0.04 + 0.027 * i, -0.193, 0.45), 0.009, 0.01, (d['led_g'], d['whiteP'], d['whiteP'], d['led_r'])[i], 10, 'y') for i in range(4)]
    b.cyl((0, -0.194, 0.46), 0.034, 0.014, d['whiteP'], 20, 'y'); b.torus((0, -0.2, 0.46), 0.034, 0.005, c, 20, 6); b.box((0.006, -0.204, 0.468), (0.004, 0.003, 0.026), d['red'], 0, R=roty(0.5))
    for sx in (-1, 1): b.pipe([(sx * 0.35, -0.16, 0.44), (sx * 0.37, -0.22, 0.4), (sx * 0.37, -0.23, 0.2), (sx * 0.35, -0.25, 0.13)], 0.007, c, 8); b.cyl((sx * 0.35, -0.19, 0.5), 0.02, 0.05, d['dark'], 12, 'y')
    mug(b, -0.18, -0.1, 0.1, d['bblue'], d['beans'], 0.036, 0.07); mug(b, 0.18, -0.1, 0.1, d['whiteP'], d['beans'], 0.036, 0.07)
    for i in range(6):
        for j in range(3): [mug(b, -0.3 + 0.12 * i, -0.08 + 0.12 * j, 0.551 + 0.052 * k, d[('whiteP', 'bblue', 'rosep')[(i + j) % 3]], None, 0.038, 0.05, 40 * i) for k in range(1 + (i * 2 + j) % 2)]
    b.push((0.56, 0.08, 0)); b.box((0, 0, 0.17), (0.17, 0.26, 0.34), d['dark'], 0.02); b.lathe((0, 0, 0.34), [(0.05, 0), (0.09, 0.09), (0.095, 0.2)], d['glassc'], 20, caps=False); b.lathe((0, 0, 0.34), [(0.048, 0.002), (0.082, 0.08), (0.0005, 0.12)], d['beans'], 18, caps=False); b.cyl((0, 0, 0.55), 0.1, 0.025, d['dark'], 20); b.bar((0, -0.13, 0.2), (0, -0.2, 0.19), 0.012, c, 8); b.pop(); P.put(b)
    P.text('CAFFEINE', tf(loc, rz)(0, 0.284, 0.32), 0.095, d['bblued'], rz + 180, extrude=0.003); P.snap('grab', tf(loc, rz)(0, -0.45, 0.3), rz + 180, 0.3 + loc[2], note='espresso machine')


def oven(P, x, y, w=2.5, dep=1.15):
    """Three-deck oven against the N wall: hinged doors with windows, loaves inside in the glow."""
    d = m_(); f = fm(); b = P.B('oven'); st = d['steel']; b.at((x, y, 0)); b.bz(-w / 2, w / 2, -dep + 0.1, 0, 0, 0.16, d['dark'], 0); hh = 0.52; z0 = 0.16; W = w - 0.62; xo = -0.27
    for j in range(3):
        z = z0 + hh * j; b.bz(-w / 2, w / 2, -dep, 0, z, z + 0.07, st, 0.006); b.bz(-w / 2, w / 2, -dep, 0, z + 0.47, z + hh, st, 0.006); [b.bz(a, c, -dep, 0, z + 0.07, z + 0.47, st, 0.004) for a, c in ((-w / 2, xo - W / 2), (xo + W / 2, w / 2))]; b.bz(xo - W / 2, xo + W / 2, -0.12, 0, z + 0.07, z + 0.47, d['dark'], 0); b.bz(xo - W / 2, xo + W / 2, -dep + 0.06, -0.12, z + 0.07, z + 0.1, d['terra'], 0)
        [b.bar((xo - W / 2 + 0.05, -0.2 - 0.24 * i, z + 0.445), (xo + W / 2 - 0.05, -0.2 - 0.24 * i, z + 0.445), 0.012, d['ember'], 8) for i in range(4)]
        for i in range(5):
            X = xo - W / 2 + W * (i + 0.5) / 5
            for v in range(2): YY = -dep + 0.3 + 0.36 * v; (boule(b, X, YY, z + 0.1, 0.105, ('ga', 'gb')[(i + v) % 2]) if j == 0 else loaf(b, X, YY, z + 0.1, 0.3, 0.055, 'ga', 90, 3) if j == 1 else tinloaf(b, X, YY, z + 0.1, 'gb', 90, 0.95))
        cx = w / 2 - 0.2; b.box((cx, -dep - 0.008, z + 0.27), (0.3, 0.016, 0.36), d['dark'], 0.005); b.box((cx, -dep - 0.018, z + 0.38), (0.2, 0.006, 0.07), d['led_r' if j else 'led_g'], 0); [b.cyl((cx - 0.07 + 0.14 * q, -dep - 0.03, z + 0.25), 0.032, 0.03, d['chrome'], 18, 'y') for q in (0, 1)]; [b.box((cx - 0.07 + 0.14 * q, -dep - 0.047, z + 0.264), (0.005, 0.004, 0.026), d['red'], 0) for q in (0, 1)]; b.cyl((cx, -dep - 0.024, z + 0.15), 0.014, 0.012, d['led_g'], 12, 'y')
        P.light('AREA', (x + xo, y - dep * 0.5, z + 0.42), 9, 0xff9a48, 0.8, aim=(x + xo, y - dep * 0.5, z))
    zt = z0 + 3 * hh; b.bz(-w / 2, w / 2, -dep, 0, zt, zt + 0.05, st, 0.006); P.put(b, 'shop:N')
    for j in range(3):
        z = z0 + hh * j; q = P.B('ovend'); q.bz(-W / 2 + 0.005, W / 2 - 0.005, -0.03, 0.012, 0.0, 0.05, st, 0.004); q.bz(-W / 2 + 0.005, W / 2 - 0.005, -0.03, 0.012, 0.34, 0.39, st, 0.004); [q.bz(a, c, -0.03, 0.012, 0.05, 0.34, st, 0.004) for a, c in ((-W / 2 + 0.005, -W / 2 + 0.08), (W / 2 - 0.08, W / 2 - 0.005), (-0.03, 0.03))]; [q.quad([(a, -0.012, 0.05), (c, -0.012, 0.05), (c, -0.012, 0.34), (a, -0.012, 0.34)], d['glassc']) for a, c in ((-W / 2 + 0.08, -0.03), (0.03, W / 2 - 0.08))]; q.bar((-W * 0.42, -0.085, 0.365), (W * 0.42, -0.085, 0.365), 0.014, d['woodd'], 10); [q.bar((e * W * 0.38, -0.03, 0.365), (e * W * 0.38, -0.085, 0.365), 0.009, d['chrome'], 8) for e in (-1, 0, 1)]
        P.joint(q, (x + xo, y - dep + 0.012, z + 0.075), 0, 'rot', 86, (0, 0, 0)[j], 'shop:N', 'x', f'oven_{j + 1}')
    P.snap('stand', (x + xo, y - dep - 0.75, 0), 180, note='oven'); P.snap('put', (x + xo, y - dep + 0.35, z0 + hh + 0.1), 0, z0 + hh + 0.1, note='oven deck'); return zt + 0.05


def mixer(P, x, y, rz=0):
    """Floor mixer with a dough hook and a steel bowl."""
    d = m_(); b = P.B('mixer'); e = d['bcream']; b.at((x, y, 0), rz); b.box((0, 0.05, 0.05), (0.62, 0.72, 0.1), e, 0.03); b.box((0, 0.3, 0.68), (0.3, 0.24, 1.2), e, 0.05); b.box((0, 0.02, 1.36), (0.34, 0.78, 0.3), e, 0.08); b.cyl((0, -0.12, 1.18), 0.09, 0.1, d['steel'], 20); b.lathe((0, -0.12, 0.42), [(0.13, 0), (0.25, 0.08), (0.29, 0.24), (0.29, 0.42), (0.302, 0.42), (0.302, 0.436), (0.28, 0.436), (0.275, 0.25), (0.0005, 0.03)], d['chrome'], 32, caps=False); b.lathe((0, -0.12, 0.42), [(0.27, 0.2), (0.22, 0.27), (0.1, 0.3), (0.0005, 0.29)], d['dough'], 24, caps=False); b.pipe([(0, -0.12, 1.14), (0, -0.12, 0.96), (0.08, -0.12, 0.88), (0.08, -0.12, 0.78), (-0.05, -0.12, 0.7)], 0.02, d['steel'], 10); [b.box((s * 0.3, -0.02, 0.8), (0.03, 0.3, 0.04), d['steel'], 0.006) for s in (-1, 1)]; b.box((0, 0.17, 0.8), (0.63, 0.06, 0.05), d['steel'], 0.008)
    b.cyl((0.18, 0.1, 1.38), 0.05, 0.03, d['dark'], 18, 'x'); b.box((0.21, 0.1, 1.4), (0.02, 0.02, 0.07), d['red'], 0.004); [b.cyl((0.175, 0.3 , 1.32 + 0.07 * i), 0.02, 0.02, d[('red', 'green')[i]], 12, 'x') for i in range(2)]; b.cyl((0, -0.375, 1.38), 0.06, 0.02, d['bblued'], 20, 'y'); P.put(b); P.snap('stand', tf((x, y, 0), rz)(0, -0.85, 0), rz + 180, note='mixer', who='bix')


def proofer(P, x, y):
    """Proving cabinet: lit, steamed-up, full of rising dough."""
    d = m_(); f = fm(); b = P.B('proofer'); b.at((x, y, 0)); w, dep, h = 0.78, 0.76, 1.95; st = d['steel']; b.bz(-w / 2, w / 2, -dep, 0, 0.08, 0.2, st, 0.008); b.bz(-w / 2, w / 2, -dep, 0, h - 0.18, h, st, 0.01); [b.bz(q * w / 2 - 0.02 * (q + 1), q * w / 2 + 0.02 * (1 - q), -dep, 0, 0.2, h - 0.18, st, 0) for q in (-1, 1)]; b.bz(-w / 2 + 0.03, w / 2 - 0.03, -0.03, 0, 0.2, h - 0.18, d['whiteP'], 0); [b.cyl((sx * 0.33, -dep / 2 + sy * 0.3, 0.04), 0.04, 0.03, d['dark'], 14, 'x') for sx in (-1, 1) for sy in (-1, 1)]; b.box((0, -dep - 0.006, h - 0.09), (0.3, 0.012, 0.09), d['dark'], 0.004); b.box((0, -dep - 0.014, h - 0.09), (0.2, 0.004, 0.05), d['led_y'], 0); b.bar((-0.3, -dep + 0.08, h - 0.2), (0.3, -dep + 0.08, h - 0.2), 0.012, d['strip'], 8)
    for i in range(6):
        z = 0.28 + 0.24 * i; tray(b, 0, -dep / 2, z, w - 0.1, dep - 0.12); [b.ball((-0.22 + 0.22 * u, -dep / 2 - 0.22 + 0.22 * v, z + 0.04), 0.062 + 0.012 * (i % 3), d['dough'], 14, 8, 0.72) for u in range(3) for v in range(3)] if i % 2 else [loaf(b, -0.22 + 0.22 * u, -dep / 2, z + 0.008, 0.5, 0.045, 'crumb', 90, 0) for u in range(3)]
    P.put(b, 'shop:N'); q = P.B('proofd'); q.quad([(0.05, 0, 0.05), (w - 0.05, 0, 0.05), (w - 0.05, 0, h - 0.45), (0.05, 0, h - 0.45)], d['glassc']); [q.bz(a, c, -0.018, 0.018, u, v, st, 0.004) for a, c, u, v in ((0, 0.05, 0, h - 0.4), (w - 0.05, w, 0, h - 0.4), (0.05, w - 0.05, 0, 0.05), (0.05, w - 0.05, h - 0.45, h - 0.4))]; q.bar((w - 0.03, -0.06, 0.7), (w - 0.03, -0.06, 1.1), 0.012, d['chrome'], 8); [q.bar((w - 0.03, -0.015, z), (w - 0.03, -0.06, z), 0.008, d['chrome'], 6) for z in (0.72, 1.08)]
    P.joint(q, (x - w / 2, y - dep - 0.022, 0.21), 0, 'rot', -105, 0, 'shop:N', name='proofer'); P.light('AREA', (x, y - dep + 0.12, h - 0.24), 5, 0xffdca8, 0.5, aim=(x, y - dep / 2, 0.3))


def pegboard(P, R):
    """Tools and moulds over the mixer; tins and labels over the bench; a rail over the sink."""
    d = m_(); b = P.B('peg'); R.on(b, 'N', 1.35, 0); b.bz(-0.98, 0.98, -0.025, 0, 1.55, 2.6, d['bblued'], 0.008); [b.cyl((-0.9 + 0.12 * i, -0.027, 1.63 + 0.12 * j), 0.006, 0.004, d['dark'], 6, 'y') for i in range(16) for j in range(8)]; c = d['chrome']
    for i, x in enumerate((-0.8, -0.62, -0.44, -0.27, -0.12, 0.03)):
        z = 2.48; b.bar((x, -0.02, z), (x, -0.07, z), 0.005, c, 6); L = 0.2
        b.bar((x, -0.055, z), (x, -0.055, z - L), 0.012, d['woodd'] if i % 2 else c, 8)
        if i in (0, 3): [b.pipe([(x, -0.055, z - L), (x + 0.045 * math.cos(a), -0.055 + 0.045 * math.sin(a), z - L - 0.09), (x + 0.03 * math.cos(a), -0.055 + 0.03 * math.sin(a), z - L - 0.17), (x, -0.055, z - L - 0.19)], 0.003, c, 5) for a in (0, 1.05, 2.1, 3.14, 4.19, 5.24)]
        elif i == 1: b.box((x, -0.055, z - L - 0.08), (0.07, 0.012, 0.16), d['red'], 0.005)
        elif i == 2: b.lathe((x, -0.07, z - L - 0.05), [(0.001, -0.03), (0.04, -0.01), (0.048, 0.02), (0.044, 0.02)], c, 16, caps=False)
        elif i == 4: b.box((x, -0.055, z - L - 0.07), (0.09, 0.006, 0.13), c, 0.003); [b.box((x - 0.03 + 0.02 * q, -0.06, z - L - 0.07), (0.006, 0.006, 0.1), d['dark'], 0) for q in range(4)]
        else: b.box((x, -0.055, z - L - 0.06), (0.05, 0.02, 0.12), d['cream'], 0.006)
    for i in range(5):                                                         # ring, heart and bundt moulds
        x, z = 0.27 + 0.27 * (i % 3), 2.36 - 0.42 * (i // 3); r = (0.11, 0.1, 0.12, 0.12, 0.1)[i]; b.torus((x, -0.05, z), r * 0.8, r * 0.3, d[('brass', 'steel', 'terra', 'steel', 'brass')[i]], 26, 10) if 0 else b.lathe((x, -0.03, z), [(r, 0), (r * 0.92, 0.05), (r * 0.5, 0.07), (r * 0.22, 0.05), (r * 0.2, 0.0)], d[('brass', 'steel', 'terra', 'steel', 'brass')[i]], 26, caps=False, R=rotx(math.pi / 2))
    b.bz(-0.95, 0.12, -0.2, -0.025, 1.66, 1.685, d['oak'], 0.005); [b.cyl((-0.86 + 0.15 * i, -0.115, 1.685 + 0.07), 0.055, 0.14, d[('rosep', 'whiteP', 'bblue', 'yellow', 'whiteP', 'rosep')[i]], 16) for i in range(6)]; P.put(b, 'shop:N')


def build(org):
    P = Place('bakery', org); d = m_(); f = fm(); rnd = random.Random(33); R = P.room('shop', X0, X1, Y0, Y1, H); k = dict(base=d['bcream'], crown=d['whiteP']); S = [(0, 1.42, d['subway'], 0), (1.42, 1.5, d['oak'], 0.02), (1.5, 3.12, d['bblue'], 0), (3.12, 3.18, d['whiteP'], 0.012), (3.18, H, d['bcream'], 0)]
    R.wall('W', S, t=0.1, sockets=(3.0,), **k); R.wall('E', S, t=0.1, sockets=(4.5, 8.4), switches=(2.75,), **k); R.wall('N', [(0, 2.7, d['subway'], 0), (2.7, 2.76, d['oak'], 0.015), (2.76, H, d['bblue'], 0)], t=0.08, sockets=(4.95,), **k); b = P.B('ribs'); b.bz(X0, X1, 0.3, 0.33, 3.26, H, d['bblue'], 0); P.put(b)
    checker(P, 'floor', X0, X1, Y0, Y1, 0.40, plain('i_bkt1', 0xfdf6e8, 0.2, coat=0.45, vary=0.05), plain('i_bkt2', 0xb7dcf0, 0.2, coat=0.45, vary=0.07), d['whiteP'])
    c = P.B('ceil'); c.bz(0.3, 8.72, 0.3, Y1 + 0.05, H, H + 0.04, d['ceil'], 0)
    for i in range(9): c.bz(X0, X1, 0.9 + 1.42 * i, 1.04 + 1.42 * i, H - 0.16, H, d['oak'], 0.012)
    for x, y in ((1.2, 3.05), (3.2, 2.4), (5.35, 5.6), (6.45, 5.6), (1.9, 4.6), (3.9, 4.6)): pendant(P, c, x, y, H, 1.05 if y > 5 else 0.95, d['bblued'] if y > 5 else d['rosep'], 0.19, 30, 0xffe6c4)
    for y in (8.3, 10.9): [tubes(P, c, x, y, H - 0.18, 1.5, 'x', 34, 0xfff4e2) for x in (2.6, 6.4)]
    P.light('AREA', (6.7, 3.1, H - 0.2), 40, 0xffeed6, 1.4, aim=(6.7, 3.1, 0)); ceiling_bits(c, [(4.5, 7.3), (4.5, 11.8)], H); ceiling_bits(c, [(7.6, 7.3)], H, 'smoke'); P.put(c, 'shop:C')
    leaf = entry(P, 6.66, d['bcream'], 'brass', lim=104); [stick(P.text(t_, (6.66 + x, 1.09, 1.68), 0.1, d['bblued'], 180, extrude=0.002), leaf[x > 0]) for t_, x in (('BYE, CRUMB', 0.55), ('BACK AT 5 A.M.', -0.55))]
    # ---- counter line
    zc = case(P, 0.9, 4.75, rnd); b = P.B('caseend'); b.bz(X0, 0.88, CY0 + 0.05, CY1, 0, CT, d['bcream'], 0.01); b.bz(X0, 0.9, CY0 + 0.02, CY1 + 0.02, CT, CT + 0.045, d['marblb'], 0.01); pot(b, 0.62, 5.55, CT + 0.045, 0.75, 'bush', 5, d['bblued']); P.put(b)
    b = P.B('counter'); x0, x1 = 4.79, 7.05; b.bz(x0, x1, CY0 + 0.06, CY1 - 0.04, 0, 0.09, d['dark'], 0); b.bz(x0, x1, CY0, CY0 + 0.05, 0.09, CT - 0.045, d['bcream'], 0.008); [b.bz(x - 0.02, x + 0.02, CY0 + 0.05, CY1 - 0.02, 0.09, CT - 0.045, d['oak'], 0.004) for x in (x0 + 0.02, 5.9, x1 - 0.02)]; b.bz(x0, x1, CY0 + 0.05, CY1 - 0.04, 0.42, 0.45, d['oak'], 0); b.bz(x0, x1, CY0 + 0.05, CY1 - 0.04, 0.09, 0.12, d['oak'], 0); n = 17; [b.box((x0 + (x1 - x0) * (i + 0.5) / n, CY0 - 0.006, 0.5), ((x1 - x0) / n - 0.012, 0.022, 0.72), d['bblue'], 0.007) for i in range(n)]; b.bz(x0 - 0.01, x1 + 0.03, CY0 - 0.05, CY1 + 0.02, CT - 0.045, CT, d['marblb'], 0.014)
    for i in range(6): b.push((4.98 + 0.13 * i, 5.7, 0.45)); [b.box((0, 0, 0.008 + 0.013 * q), (0.11, 0.3, 0.011), d['card'], 0.002) for q in range(6 + 3 * (i % 3))]; b.pop()
    [b.box((6.2 + 0.3 * i, 5.62, 0.45 + 0.03 + 0.055 * j), (0.26, 0.26, 0.05), d['whiteP'], 0.004) for i in range(3) for j in range(5 - i)]; [b.cyl((5.05 + 0.13 * i, 5.6, 0.12 + 0.13), 0.05, 0.26, d['whiteP'], 16) for i in range(5)]; P.put(b)
    register(P, (5.42, CY0 + 0.13, CT), 180); espresso(P, (6.42, 5.52, CT), 180)
    # tip jar, bags, cake dome, box with ribbon, the plate of samples
    b = P.B('ontop'); z = zc; cake(b, 1.6, 5.68, z, 0.15, 0.17, 'velvet', 'cream', 'cream', 3, 'straw', 60, 8, None, 3, 8, 0.1); b.lathe((1.6, 5.68, z + 0.11), [(0.2, 0), (0.2, 0.2), (0.17, 0.28), (0.09, 0.325), (0.0005, 0.335)], d['glassc'], 30, caps=False); b.ball((1.6, 5.68, z + 0.46), 0.022, d['brass'], 12, 8)
    b.lathe((2.5, 5.68, z), [(0.09, 0), (0.09, 0.01), (0.016, 0.03), (0.014, 0.1), (0.15, 0.115), (0.152, 0.128)], d['whiteP'], 28, caps=False); b.cyl((2.5, 5.68, z + 0.122), 0.148, 0.006, d['whiteP'], 28); [cookie_(b, 2.5 + 0.085 * math.cos(a) * (q > 0), 5.68 + 0.085 * math.sin(a) * (q > 0), z + 0.126 + 0.012 * (i % 2), 0.036, i) for i, (a, q) in enumerate([(0, 0)] + [(1.047 * j, 1) for j in range(6)])]
    for j, (x, w_) in enumerate(((3.35, 0.34), (3.35, 0.28), (3.36, 0.2))): zz = z + (0, 0.17, 0.32)[j]; hh = (0.17, 0.15, 0.11)[j]; b.box((x, 5.68, zz + hh / 2), (w_, w_, hh), d['whiteP'], 0.004); b.box((x, 5.68, zz + hh / 2), (0.024, w_ + 0.006, hh + 0.005), d['rosep'], 0.002); b.box((x, 5.68, zz + hh / 2), (w_ + 0.006, 0.024, hh + 0.005), d['rosep'], 0.002)
    zz = z + 0.43; [b.torus((3.36 + s * 0.035, 5.68, zz + 0.022), 0.028, 0.008, d['rosep'], 14, 6) for s in (-1, 1)]
    basket(b, 4.3, 5.66, z, 0.42, 0.3, 0.1); [bun(b, -0.13 + 0.13 * i, -0.06 + 0.12 * j, 0.035, 0.06, ('ga', 'gb')[(i + j) % 2]) for i in range(3) for j in range(2)]; bun(b, 0.0, 0.0, 0.1, 0.06, 'ga'); b.pop()
    z = CT; b.lathe((5.05, 5.32, z), [(0.05, 0), (0.055, 0.02), (0.055, 0.12), (0.045, 0.14), (0.047, 0.15)], d['glassc'], 20, caps=False); [b.cyl((5.05 + rnd.uniform(-0.03, 0.03), 5.32 + rnd.uniform(-0.03, 0.03), z + 0.006 + 0.006 * i), 0.012, 0.004, d[('brass', 'chrome')[i % 2]], 12, 'z') for i in range(12)]; b.box((5.055, 5.32, z + 0.1), (0.05, 0.004, 0.09), d['green'], 0, rz=30); napkins(b, 5.9, 5.32, z); P.put(b)
    lab = P.B('bagsup')
    for i, (x, s) in enumerate(((5.98, 1.0),)): paperbag(lab, 5.92, 5.72, CT, 0.24, 0.34, 0.14, 180)
    P.put(lab); P.pic('bak_bag', (5.92, 5.645, CT + 0.17), 0.17, 0.221, 0, rx=88); P.text('TIPS = BUTTER', (5.05, 5.262, z + 0.06), 0.021, d['bblued'], 0, extrude=0.001); P.pic('bak_box', (3.35, 5.505, zc + 0.085), 0.12, 0.12, 0); P.pic('bak_rule', (4.08, CY0 + 0.006, 0.66), 0.3, 0.18, 0)
    # flap in the counter
    q = P.B('gate'); q.bz(0.01, 0.86, -0.02, 0.02, 0.14, 0.92, d['bblue'], 0.008); q.bz(0.0, 0.87, -0.03, 0.03, 0.92, 0.96, d['oak'], 0.008); [q.box((0.435, s * 0.022, 0.52), (0.6, 0.012, 0.5), d['bcream'], 0.006) for s in (-1, 1)]; [q.cyl((0, 0, z_), 0.014, 0.08, d['brass'], 10) for z_ in (0.25, 0.8)]; o = P.joint(q, (7.10, 5.6, 0), 0, 'rot', 88, 0, name='gate'); stick(P.text('STAFF & SMELLS ONLY', (7.535, 5.565, 0.55), 0.055, d['bblued'], 0, extrude=0.002), o)
    b = P.B('gatepost'); b.bz(7.99, X1, CY0 + 0.05, CY1, 0, CT - 0.045, d['bcream'], 0.01); b.bz(7.97, X1, CY0 + 0.02, CY1 + 0.02, CT - 0.045, CT, d['marblb'], 0.012); [b.box((8.05 + 0.13 * i, CY0 + 0.044, 0.5), (0.118, 0.022, 0.76), d['bblue'], 0.007) for i in range(5)]
    for i in range(3): b.lathe((8.15 + 0.19 * i, 5.6, CT), [(0.07, 0), (0.075, 0.01), (0.075, 0.2), (0.06, 0.22)], d['glassc'], 20, caps=False); b.cyl((8.15 + 0.19 * i, 5.6, CT + 0.23), 0.066, 0.03, d['oak'], 20); [cookie_(b, 8.15 + 0.19 * i, 5.6, CT + 0.006 + 0.014 * j, 0.05, i * 9 + j) if i != 1 else [macaron(b, 8.15 + 0.19 + 0.03 * math.cos(a + j), 5.6 + 0.03 * math.sin(a + j), CT + 0.006 + 0.03 * j, ('pink', 'mint', 'blue')[int(a / 2)]) for a in (0, 2.1, 4.2)] for j in range(11 if i != 1 else 5)]
    P.put(b)
    # ---- hanging boards
    b = P.B('boards')
    for x, w_ in ((2.0, 1.75), (4.05, 1.75), (5.6, 0.86)): [b.bar((x + s * (w_ / 2 - 0.12), 6.02, 3.5), (x + s * (w_ / 2 - 0.12), 6.02, H), 0.006, d['iron'], 6) for s in (-1, 1)]; b.box((x, 6.045, 2.87), (w_ + 0.08, 0.035, 1.3), d['oak'], 0.01)
    P.put(b); P.pic('bak_bread', (2.0, 6.023, 2.87), 1.70, 1.209, 0, glow_=0.25); P.pic('bak_menu', (4.05, 6.023, 2.87), 1.70, 1.209, 0, glow_=0.25); P.pic('bak_special', (5.6, 6.023, 2.87), 0.86, 1.167, 0, glow_=0.25)
    # ---- bread wall between shop and kitchen: see-through shelves
    b = P.B('breadwall'); a0, a1, yb = X0 + 0.02, 4.7, 7.2; [b.bz(x - 0.025, x + 0.025, yb, yb + 0.46, 0, 2.15, d['oak'], 0.006) for x in (a0 + 0.025, 1.8, 3.25, a1 - 0.025)]; b.bz(a0, a1, yb - 0.01, yb + 0.47, 2.15, 2.2, d['oak'], 0.01); zs = (0.12, 0.62, 1.1, 1.56); [b.bz(a0 + 0.05, a1 - 0.05, yb + 0.01, yb + 0.45, z_ - 0.03, z_, d['oak'], 0.004) for z_ in zs]; b.bz(a0, a1, yb + 0.03, yb + 0.43, 0, 0.09, d['dark'], 0)
    bays = ((a0 + 0.05, 1.775), (1.825, 3.225), (3.275, a1 - 0.05)); T = {(0, 1): 10, (1, 1): 12, (2, 1): 13, (0, 2): 10, (1, 2): 0, (2, 2): 12, (0, 3): 13, (1, 3): 10, (2, 3): 14}
    for i, (u0, u1) in enumerate(bays):
        for j in (1, 2, 3):
            z_, m = zs[j], (u1 - u0) / 2
            for q in range(2):
                X = u0 + m * (q + 0.5); basket(b, X, yb + 0.22, z_ + 0.02, m - 0.07, 0.36, 0.09, 0, 13); kind = (i + j + 0) % 4
                if (i, j) == (1, 2): [croissant(b, -m / 2 + 0.14 + (m - 0.28) * u / 2, -0.08 + 0.15 * v, 0.035, 1.25, 10 * (u - 1)) for u in range(3) for v in range(2)]
                elif kind == 1: [boule(b, -m / 2 + 0.18 + (m - 0.36) * u, -0.07 + 0.15 * v, 0.035, 0.098, ('ga', 'rye')[(u + v + i) % 2]) for u in range(2) for v in range(2)]
                elif kind == 2: [loaf(b, 0, -0.12 + 0.08 * u, 0.035 + 0.0, m - 0.16, 0.052, ('ga', 'gb')[u % 2], 0, 4) for u in range(4)]
                elif kind == 3: [tinloaf(b, -0.1 + 0.0 + (m - 0.4) * (u - 0.5) + 0.1, -0.08 + 0.16 * v, 0.035, ('ga', 'rye')[(u + v) % 2], 0, 0.95) for u in range(2) for v in range(2)]
                else: [bun(b, -m / 2 + 0.12 + (m - 0.24) * u / 3, -0.1 + 0.12 * v, 0.035, 0.056, ('ga', 'gb')[(u + v) % 2]) for u in range(4) for v in range(3)]
                b.pop()
            tag(P, T[i, j], ((u0 + u1) / 2, yb + 0.004, z_ - 0.02 + 0.045), 0, 0.12, rx=90)
        for q in range(2): X = u0 + (u1 - u0) * (0.27 + 0.46 * q); b.box((X, yb + 0.23, 0.12 + 0.17), (0.5, 0.34, 0.33), d['card'] if (i + q) % 2 else d['oak'], 0.008); b.box((X, yb + 0.056, 0.36), (0.12, 0.008, 0.03), d['dark'], 0.003)
    for i in range(2):                                                         # baguettes standing in tall baskets on top
        X = 1.25 + 2.5 * i; b.lathe((X, yb + 0.23, 2.2), [(0.12, 0), (0.15, 0.24), (0.158, 0.25), (0.14, 0.24), (0.11, 0.02)], d['wick'], 24, caps=False)
        for q in range(7): a = q * 0.9; b.push((X + 0.075 * math.cos(a), yb + 0.23 + 0.075 * math.sin(a), 2.22 + 0.27), R=rotz(a) @ roty(math.pi / 2 - 0.13)); loaf(b, 0, 0, -0.024, 0.56, 0.036, ('ga', 'gb')[q % 2], 0, 5); b.pop()
    for i in range(6): b.cyl((2.05 + 0.17 * i, yb + 0.24, 2.2 + 0.09), 0.06, 0.18, d[('whiteP', 'bblue', 'rosep')[i % 3]], 18); b.cyl((2.05 + 0.17 * i, yb + 0.24, 2.39), 0.062, 0.02, d['oak'], 18)
    P.put(b)
    for u0, u1 in bays: P.light('AREA', ((u0 + u1) / 2, yb - 0.45, 2.55), 12, 0xffe2b4, 0.9, aim=((u0 + u1) / 2, yb + 0.2, 1.2))
    # ---- shop window with a wedding cake
    b = P.B('window'); b.bz(0.42, 4.95, 0.36, 1.02, 0, 0.42, d['bcream'], 0.012); b.bz(0.40, 4.97, 0.35, 1.05, 0.42, 0.46, d['oak'], 0.008); [b.box((0.55 + 0.13 * i, 1.026, 0.22), (0.118, 0.02, 0.32), d['bblue'], 0.007) for i in range(34)]; z = 0.46; X, Y = 2.65, 0.70
    b.cyl((X, Y, z + 0.03), 0.31, 0.06, d['oak'], 40); zz = z + 0.06
    for i, (r, h, ic) in enumerate(((0.27, 0.2, 'cream'), (0.2, 0.19, 'blue'), (0.135, 0.17, 'cream'), (0.08, 0.13, 'pink'))): cake(b, X, Y, zz, r, h, 'sponge', ic, 'cream', 3, ('berry', 'blueb', 'berry', '')[i], 0, 0, None, i, (16, 13, 10, 0)[i]); zz += h + 0.008
    for s, m, sc in ((-1, 'dark', 1.0), (1, 'whiteP', 0.62)): b.box((X + s * 0.028, Y, zz + 0.05 * sc), (0.045 * sc, 0.034 * sc, 0.09 * sc), d[m], 0.005); b.box((X + s * 0.028, Y, zz + 0.115 * sc), (0.04 * sc, 0.036 * sc, 0.04 * sc), f['crumb'], 0.004)
    for X, k_ in ((1.05, 0), (4.3, 1)):
        zz = z; b.cyl((X, Y, zz + 0.26), 0.014, 0.52, d['brass'], 12)
        for j, r in enumerate((0.25, 0.185, 0.12)):
            zj = z + 0.03 + 0.21 * j; b.lathe((X, Y, zj), [(r, 0), (r + 0.01, 0.012), (0.0005, 0.012)], d['whiteP'], 32, caps=False); n = (11, 8, 5)[j]
            for q in range(n): a = 2 * math.pi * q / n; (cupcake if k_ == 0 else donut)(b, X + (r - 0.045) * math.cos(a), Y + (r - 0.045) * math.sin(a), zj + 0.013, ('pink', 'blue', 'cream', 'lemon')[q % 4] if k_ == 0 else ('pink', 'choc', 'blue', 'cream')[q % 4], seed=q)
    for X, m_c, dr in ((1.78, 'pink', 'choc'), (3.5, 'mint', 'cream')): cake(b, X, Y - 0.02, z, 0.16, 0.14, 'sponge', m_c, 'cream', 3, 'berry', 0, 0, dr, 7, 8, 0.16)
    P.put(b); [P.light('SPOT', (x, 1.5, H - 0.25), 60, 0xffe9c8, 0.08, aim=(x, 0.7, 0.6), spot=50) for x in (1.1, 2.65, 4.3)]
    # ---- bistro corner
    b = P.B('tables'); tops = ((1.12, 3.3), (3.05, 2.35))
    for x, y in tops: b.lathe((x, y, 0), [(0.23, 0), (0.22, 0.02), (0.05, 0.05), (0.03, 0.12), (0.03, 0.66), (0.16, 0.70)], d['iron'], 24, caps=False); b.lathe((x, y, 0.70), [(0.39, 0), (0.4, 0.012), (0.4, 0.028), (0.39, 0.04), (0.0005, 0.04)], d['marblb'], 40, caps=False); b.torus((x, y, 0.72), 0.402, 0.009, d['brass'], 40, 6)
    z = 0.74; plate(b, 1.0, 3.08, z); croissant(b, 1.0, 3.07, z + 0.012, 1.1, 20); plate(b, 1.2, 3.52, z); cakeslice(b, 1.2, 3.5, z + 0.012, 0.11, 0.08, 'velvet', rz=160); mug(b, 0.86, 3.3, z, d['bblue'], d['beans']); mug(b, 1.36, 3.28, z, d['rosep'], d['beans'], a=180); plate(b, 2.86, 2.35, z); cupcake(b, 2.86, 2.35, z + 0.012, 'mint', top='sprinkle'); napkins(b, 3.05, 2.6, z); b.push((3.28, 2.33, z)); cake(b, 0, 0, 0.0, 0.12, 0.12, 'cocoa', 'choc', 'pink', 3, 'berry', 96, -60, None, 5, 7); b.pop(); [b.lathe((x, y, z), [(0.028, 0), (0.034, 0.05), (0.02, 0.09), (0.024, 0.1)], d['bblued'], 14, caps=False) for x, y in ((1.12, 3.3),)]; [b.pipe([(1.12, 3.3, z + 0.03), (1.12 + 0.02 * i, 3.3 + 0.01 * i, z + 0.2)], 0.003, f['leaf'], 5) for i in (-1, 0, 1)]; [b.ball((1.12 + 0.02 * i, 3.3 + 0.01 * i, z + 0.21), 0.02, f[('pink', 'lemon', 'lila')[i + 1]], 10, 7) for i in (-1, 0, 1)]; P.put(b)
    chair(P, (1.12, 4.05, 0), 0, 'bblued', 'oak'); chair(P, (1.12, 2.55, 0), 180, 'bblued', 'oak'); chair(P, (2.3, 2.35, 0), 90, 'bblued', 'oak'); bigchair(P, (4.34, 2.35, 0), -90); P.snap('put', (3.05, 2.35, z), 0, z, note='bistro table')
    P.on('bak_p1', R, 'W', 2.2, 2.1, 0.68, 0.963, frame=d['oak']); P.on('bak_p2', R, 'W', 3.35, 2.1, 0.68, 0.963, frame=d['oak']); b = P.B('neon'); R.on(b, 'W', 4.62, 2.25, 0.05); b.pipe([(0.42 * math.cos(a) * 0.9, 0, 0.30 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 41)], 0.012, glow('i_bkneon', 0xff7ab0, 6, 7), 8); P.put(b, 'shop:W'); P.text('EAT', (X0 + 0.05, 4.62, 2.34), 0.2, glow('i_bkneon2', 0x8fe0ff, 5, 6), 90, 'shop:W', extrude=0.01); P.text('FEELINGS', (X0 + 0.05, 4.62, 2.14), 0.115, glow('i_bkneon2', 0x8fe0ff, 5, 6), 90, 'shop:W', extrude=0.01)
    drinks_fridge(P, (X1 - 0.02, 4.35, 0), -90, 0.8, 2.05, 0.66, (5,), rnd, 1, 'MILK ETC', 'bblued', 'shop:E'); P.on('corkboard', R, 'E', 3.05, 1.95, 0.9, 0.6, frame=d['oak']); b = P.B('mat'); b.bz(5.55, 7.75, 1.25, 2.1, 0, 0.012, d['bblued'], 0.004); P.put(b); P.text('CRUMBS WELCOME', (6.66, 1.67, 0.014), 0.17, d['whiteP'], 180, rx=0, extrude=0.001); b = P.B('bits'); bin_(b, 8.4, 3.55, 0, 0.17, 0.6, d['bblued'], seed=6); [b.cyl((x, y, 0.45), 0.02, 0.9, d['brass'], 12) for x, y in ((5.05, 4.2 - 0.0), ) if 0]; P.put(b)
    # ---- kitchen: oven, decorating table, mixer, dough bench, sink, racks
    xo = 6.95; zt = oven(P, xo, Y1 - 0.01); hood(P, (xo, Y1, 0), 0, 2.6, 2.15, H, 1.2, 'shop:N'); b = P.B('ovtop'); [tray(b, xo - 0.7 + 0.7 * i, Y1 - 0.5, zt + 0.0, 0.5, 0.7) for i in range(3)]; P.put(b)
    tx, ty, tw, tl, th = 6.2, 9.05, 2.0, 0.95, 0.92; b = P.B('deco'); b.bz(tx - tw / 2, tx + tw / 2, ty - tl / 2, ty + tl / 2, th - 0.05, th, d['marblb'], 0.014); b.bz(tx - tw / 2 + 0.05, tx + tw / 2 - 0.05, ty - tl / 2 + 0.05, ty + tl / 2 - 0.05, th - 0.12, th - 0.05, d['oak'], 0.004); [b.box((tx + sx * (tw / 2 - 0.09), ty + sy * (tl / 2 - 0.09), (th - 0.12) / 2), (0.08, 0.08, th - 0.12), d['oak'], 0.01) for sx in (-1, 1) for sy in (-1, 1)]; b.bz(tx - tw / 2 + 0.08, tx + tw / 2 - 0.08, ty - tl / 2 + 0.08, ty + tl / 2 - 0.08, 0.24, 0.27, d['oak'], 0.004)
    b.cyl((tx, ty - 0.17, th + 0.012), 0.12, 0.024, d['steel'], 32); b.cyl((tx, ty - 0.17, th + 0.045), 0.03, 0.05, d['steel'], 16)          # the cake stands near the shop side
    for i, m in enumerate(('pink', 'blue', 'lemon', 'mint')): X, Y = tx - 0.82 + 0.17 * i, ty - 0.3 + 0.03 * (i % 2); b.lathe((X, Y, th), [(0.045, 0), (0.07, 0.05), (0.074, 0.05), (0.047, -0.0)], d['whiteP'], 20, caps=False); b.cyl((X, Y, th + 0.036), 0.06, 0.012, f[m], 20)
    for i, (m, a) in enumerate((('pink', 24), ('cream', -12))): b.push((tx - 0.66 + 0.26 * i, ty + 0.2, th + 0.036), rz=a); b.smooth_lathe((0, 0.14, 0), [(0.0008, 0), (0.03, 0.02), (0.04, 0.08), (0.03, 0.17), (0.01, 0.25)], f[m], 16, R=rotx(math.pi / 2)); b.lathe((0, -0.11, 0), [(0.012, 0), (0.004, 0.045)], d['chrome'], 12, R=rotx(math.pi / 2)); b.pop()
    for i in range(6): cupcake(b, tx + 0.42 + 0.11 * (i % 3), ty - 0.3 + 0.12 * (i // 3), th, ('pink', 'mint', 'blue')[i % 3], top='sprinkle' if i < 4 else '', seed=i)
    b.bar((tx + 0.45, ty + 0.12, th + 0.008), (tx + 0.72, ty + 0.16, th + 0.008), 0.006, d['steel'], 8); b.box((tx + 0.72, ty + 0.27, th + 0.008), (0.22, 0.03, 0.004), d['chrome'], 0, rz=20); b.box((tx + 0.55, ty + 0.25, th + 0.02), (0.1, 0.026, 0.024), d['woodd'], 0.008, rz=20); sprinkle(b, tx + 0.1, ty + 0.2, th + 0.003, 0.2, 60, rnd); [b.lathe((tx - 0.2 + 0.09 * i, ty + 0.36, th), [(0.03, 0), (0.03, 0.08), (0.02, 0.09)], f[('sp1', 'sp2', 'sp3', 'sp4')[i]], 14) for i in range(4)]
    for i, r in enumerate((0.17, 0.15, 0.12)): b.lathe((tx - 0.6, ty, 0.27 + 0.05 * i), [(r * 0.5, 0), (r, 0.12), (r * 1.03, 0.12), (r * 0.5, 0.01)], d['chrome'], 26, caps=False)
    [b.cyl((tx + 0.1 + 0.36 * i, ty, 0.27 + 0.1), 0.14, 0.2, d[('whiteP', 'bblued', 'rosep')[i]], 24) for i in range(3)]; P.put(b)
    q = P.B('turncake'); q.cyl((0, 0, 0.008), 0.24, 0.016, d['steel'], 40); cake(q, 0, 0, 0.016, 0.2, 0.2, 'sponge', 'cream', 'pink', 4, 'berry', 0, 0, None, 2, 0); [rosette(q, 0.155 * math.cos(a), 0.155 * math.sin(a), 0.222, 0.032, f['pink']) for a in [2 * math.pi * i / 12 for i in range(8)]]; [berry(q, 0.155 * math.cos(a), 0.155 * math.sin(a), 0.262, 0.017) for a in [2 * math.pi * i / 12 for i in range(5)]]; [q.ball((0.203 * math.cos(a), 0.203 * math.sin(a), 0.034), 0.014, f['pink'], 8, 6) for a in [2 * math.pi * i / 44 for i in range(30)]]; P.joint(q, (tx, ty - 0.17, th + 0.07), 0, 'rot', 360, 0, name='turntable'); P.text('HAPPY LEG D', (tx, ty - 0.2, th + 0.07 + 0.2235), 0.05, f['berry'], 0, rx=0, extrude=0.002)
    P.snap('stand', (tx, ty + 0.9, 0), 0, note='decorating'); P.snap('stand', (tx, ty - 1.1, 0), 180, note='decorating table, shop side'); P.snap('put', (tx + 0.1, ty - 0.2, th), 0, th, note='decorating table'); P.pic('bak_order', (tx - 0.9, ty + 0.05, th + 0.004), 0.15, 0.2, 14, rx=0)
    mixer(P, 0.95, 11.95, 0); b = P.B('bench'); steel_table(b, X0 + 0.42, 9.35, 0.8, 2.3); z = 0.92; b.lathe((0.72, 9.5, z), [(0.34, 0.001), (0.3, 0.004), (0.0005, 0.005)], d['flour'], 30, caps=False)
    for i in range(12): X, Y = 0.52 + 0.17 * (i % 3), 8.5 + 0.16 * (i // 3); b.ball((X, Y, z + 0.03), 0.055, d['dough'], 14, 8, 0.7)
    b.lathe((0.72, 9.5, z), [(0.17, 0.003), (0.18, 0.03), (0.13, 0.07), (0.0005, 0.085)], d['dough'], 26, caps=False); b.push((0.72, 9.86, z + 0.036), rz=82); b.cyl((0, 0, 0), 0.036, 0.34, d['woodl'], 18, 'x'); [b.cyl((s * 0.22, 0, 0), 0.015, 0.1, d['woodd'], 12, 'x') for s in (-1, 1)]; b.pop()
    b.box((0.72, 10.15, z + 0.05), (0.3, 0.26, 0.1), d['steel'], 0.02); b.lathe((0.72, 10.15, z + 0.1), [(0.05, 0), (0.05, 0.02), (0.17, 0.03), (0.175, 0.045)], d['chrome'], 26, caps=False); b.box((0.885, 10.15, z + 0.05), (0.01, 0.12, 0.05), d['led_g'], 0); [b.box((0.6 + 0.12 * (i % 2), 10.41 + 0.01 * i, z + 0.05 + 0.0), (0.1, 0.06, 0.1), f['lemon'], 0.004) for i in range(2)]
    for i in range(3): crate(b, X0 + 0.42, 8.6 + 0.72 * i, 0.235, 0.6, 0.6, 0.22, d['bblued'], None, rnd)
    P.put(b); P.snap('stand', (1.7, 9.5, 0), 90, note='dough bench'); P.snap('put', (0.8, 9.2, z), 90, z, note='dough bench')
    b = P.B('walls'); [b.bz(X0, X0 + 0.26, 8.4, 10.8, z_, z_ + 0.03, d['oak'], 0.005) for z_ in (1.75, 2.15)]; [b.box((X0 + 0.02, y, z_ - 0.06), (0.03, 0.03, 0.12), d['iron'], 0) for y in (8.7, 10.5) for z_ in (1.75, 2.15)]
    for i in range(12):
        y = 8.52 + 0.195 * i; m = d[('whiteP', 'bblue', 'rosep', 'oak')[i % 4]]; h_ = 0.14 + 0.05 * (i % 3); b.cyl((X0 + 0.13, y, 1.78 + h_ / 2), 0.065, h_, m, 18); b.cyl((X0 + 0.13, y, 1.78 + h_ + 0.01), 0.067, 0.02, d['oak'], 18)
        if i % 2: b.lathe((X0 + 0.13, y, 2.18), [(0.05, 0), (0.09, 0.1), (0.094, 0.1), (0.05, 0.005)], d['chrome'], 20, caps=False)
        else: b.box((X0 + 0.13, y, 2.18 + 0.11), (0.1, 0.14, 0.22), d['flour'], 0.012)
    P.put(b, 'shop:W')
    b = P.B('sacks')
    for x, y, z_, a in ((1.75, 12.2, 0, 4), (2.27, 12.22, 0, -5), (2.02, 12.2, 0.22, 90), (2.05, 11.7, 0, 20)): b.push((x, y, z_ + 0.11), rz=a); b.box((0, 0, 0), (0.46, 0.7, 0.21), d['linen'], 0.08); [b.box((0, s * 0.36, 0), (0.4, 0.05, 0.05), d['linen'], 0.02) for s in (-1, 1)]; b.pop()
    b.lathe((2.05, 11.62, 0), [(0.4, 0.001), (0.33, 0.004), (0.0005, 0.004)], d['flour'], 28, caps=False); P.put(b); P.text('FLOUR', (2.0, 12.19, 0.4315), 0.11, d['bblued'], 90, rx=0, extrude=0.001); P.text('POWER', (1.88, 12.19, 0.4315), 0.05, d['bblued'], 90, rx=0, extrude=0.001)
    b = P.B('sinkb'); b.at((0, Y1, 0)); sink(b, 4.15, 0, 1.3, 0.65, 0.92, 2, dishes=3); P.put(b, 'shop:N'); b = P.B('shelfn'); b.bz(3.4, 4.95, Y1 - 0.3, Y1, 1.85, 1.88, d['steel'], 0.004); [b.lathe((3.62 + 0.24 * i, Y1 - 0.15, 1.88), [(0.09, 0), (0.1, 0.0), (0.1, 0.12 + 0.03 * (i % 2)), (0.094, 0.12), (0.092, 0.01)], d['chrome' if i % 2 else 'steel'], 22, caps=False) for i in range(6)]; P.put(b, 'shop:N')
    # speed rack with trays of croissants
    b = P.B('rack'); [b.bar((sx * 0.26, sy * 0.33, 0.1), (sx * 0.26, sy * 0.33, 1.85), 0.014, d['steel'], 8) for sx in (-1, 1) for sy in (-1, 1)]; [b.cyl((sx * 0.26, sy * 0.33, 0.045), 0.045, 0.03, d['dark'], 14, 'x') for sx in (-1, 1) for sy in (-1, 1)]; [b.bar((-0.26, sy * 0.33, z_), (0.26, sy * 0.33, z_), 0.012, d['steel'], 8) for sy in (-1, 1) for z_ in (0.1, 1.85)]
    for i in range(7):
        z_ = 0.24 + 0.23 * i; [b.box((sx * 0.245, 0, z_ - 0.006), (0.03, 0.68, 0.008), d['steel'], 0) for sx in (-1, 1)]; tray(b, 0, 0, z_, 0.46, 0.64)
        for u in range(3):
            for v in range(4): X, Y = -0.14 + 0.14 * u, -0.22 + 0.15 * v; (croissant(b, X, Y, z_ + 0.008, 0.8, 90) if i % 3 == 0 else bun(b, X, Y, z_ + 0.008, 0.05, ('ga', 'gb')[i % 2]) if i % 3 == 1 else tart(b, X, Y, z_ + 0.008, 0.05, 'lemon'))
    P.put(b, None, (8.25, 10.35, 0), 0)['movable'] = 1
    P.text('BAKED BEFORE YOU WOKE UP', (6.95, Y1 - 0.0, 2.95) if 0 else (3.0, Y1 - 0.01, 3.02), 0.2, d['bblued'], 0, 'shop:N', extrude=0.012); P.on('bak_order', R, 'E', 8.0, 1.95, 0.3, 0.4, frame=d['oak']); b = P.B('clock'); R.on(b, 'E', 9.0, 2.45, 0.02); clock_(b, 0, 0.2, d['bblued'], 5, 12); P.put(b, 'shop:E'); b = P.B('aprons'); b.bz(X1 - 0.03, X1, 8.5, 9.6, 1.62, 1.7, d['oak'], 0.005)
    for i in range(3): y = 8.7 + 0.35 * i; b.cyl((X1 - 0.05, y, 1.66), 0.012, 0.06, d['brass'], 10, 'x'); b.box((X1 - 0.055, y, 1.28), (0.035, 0.26, 0.66), d[('bblue', 'whiteP', 'rosep')[i]], 0.012); b.box((X1 - 0.076, y, 1.16), (0.01, 0.16, 0.14), d[('whiteP', 'bblue', 'whiteP')[i]], 0.004)
    P.put(b, 'shop:E'); mop(P, (5.22, 12.3, 0)); proofer(P, 3.02, Y1); pegboard(P, R); extinguisher(b := P.B('ext')); P.put(b, 'shop:E', (X1, 7.35, 0.55), -90); wet_sign(P, (5.0, 11.4, 0), 30) if 0 else None
    P.snap('stand', (5.5, 6.65, 0), 0, note='behind the till', who='bix'); P.snap('stand', (3.15, 4.3, 0), 180, note='in front of the cake case', who='brutus'); P.snap('stand', (5.45, 4.55, 0), 180, note='in front of the till'); return P
